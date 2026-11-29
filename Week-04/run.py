"""Predict dispatch-to-door minutes, then allocate four daily priority slots."""
from common import DATA, pd, plt, figure, publish
import numpy as np
from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

df = pd.read_csv(DATA/'shipments.csv').sort_values(['date','id']).reset_index(drop=True)
dates = sorted(df.date.unique())
df['day'] = (pd.to_datetime(df.date)-pd.Timestamp(dates[0])).dt.days
df['howrah_peak'] = ((df.lane=='Howrah') & (df.peak==1)).astype(int)
features=['lane','km','peak','rain','day','howrah_peak']
target='actual_min'
def design(estimator):
    return make_pipeline(ColumnTransformer([('lane', OneHotEncoder(handle_unknown='ignore'), ['lane'])],
                                            remainder='passthrough'), estimator)
models={'Median baseline':design(DummyRegressor(strategy='median')),
        'Linear regression':design(LinearRegression()),
        'Forest depth 5':design(RandomForestRegressor(n_estimators=80,max_depth=5,random_state=42,n_jobs=1)),
        'Forest depth 10':design(RandomForestRegressor(n_estimators=80,max_depth=10,random_state=42,n_jobs=1))}
def scores(y,p):
    return [mean_absolute_error(y,p),np.sqrt(mean_squared_error(y,p)),r2_score(y,p)]
rows=[]
for stop in [75,100,125]:
    tr=df[df.date.isin(dates[:stop])]
    va=df[df.date.isin(dates[stop:stop+25])]
    for name, estimator in models.items():
        fitted=clone(estimator).fit(tr[features],tr[target])
        rows.append([name,stop,va.date.min(),va.date.max(),*scores(va[target],fitted.predict(va[features]))])
cv=pd.DataFrame(rows,columns=['model','train_days','valid_start','valid_end','mae','rmse','r2'])
winner=cv.groupby('model').mae.mean().idxmin()
train=df[df.date.isin(dates[:150])]
test=df[df.date.isin(dates[150:])].copy()
metrics=[]
for name in [winner]+(['Median baseline'] if winner!='Median baseline' else []):
    pred=clone(models[name]).fit(train[features],train[target]).predict(test[features])
    metrics.append([name,*scores(test[target],pred)])
    if name==winner:
        test['predicted_min']=pred
test['error_min']=test.predicted_min-test.actual_min
test['expected_gain']=(test.predicted_min-test.promise_min).clip(0,18)
scenarios=[]
for slots in [2,4,6]:
    chosen=test[test.expected_gain>0].sort_values(['date','expected_gain','id'],ascending=[True,False,True]).groupby('date').head(slots)
    first=test.groupby('date').head(slots)
    for policy, idx in [('Forecast priority',chosen.index),('Booking order',first.index)]:
        flag=test.index.isin(idx)
        simulated=(test.actual_min-18*flag).clip(lower=0)
        gain=test.late_min-(simulated-test.promise_min).clip(lower=0)
        scenarios.append([policy,slots,int(flag.sum()),gain.sum(),int((simulated<=test.promise_min).sum()-test.on_time.sum())])
        if slots==4 and policy=='Forecast priority':
            test['selected']=flag.astype(int)
            test['scenario_min']=simulated
scenario=pd.DataFrame(scenarios,columns=['policy','slots_per_day','used_slots','late_minutes_saved','extra_on_time'])
metrics=pd.DataFrame(metrics,columns=['model','mae','rmse','r2'])
plt.scatter(test.actual_min,test.predicted_min,s=9,alpha=.4,color='#087e83')
lo=min(test.actual_min.min(),test.predicted_min.min())
hi=max(test.actual_min.max(),test.predicted_min.max())
plt.plot([lo,hi],[lo,hi],color='#c56d30',linestyle='--')
figure('holdout','Predictions on the final 30 dispatch dates','Observed minutes','Predicted minutes')
scenario.pivot(index='slots_per_day',columns='policy',values='late_minutes_saved').plot.bar(color=['#95a6ad','#087e83'])
figure('capacity','Effect of assumed priority capacity','Slots available per day','Late minutes avoided (scenario)')
publish({'predictions':test,'cv':cv,'holdout':metrics,'scenarios':scenario})
