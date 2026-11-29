from common import DATA, pd, plt, figure, publish
import numpy as np

df = pd.read_csv(DATA/'shipments.csv')
df['month'] = df.date.str[:7]
month = df.groupby('month').agg(volume=('id','size'),on_time_pct=('on_time','mean'),
    mean_cost=('cost_inr','mean')).reset_index()
month.on_time_pct *= 100
month.plot(x='month',y='on_time_pct',marker='o',legend=False,color='#087e83')
figure('trend','Service reliability by dispatch month','Dispatch month','On time (%)')
plt.hist(df.actual_min,bins=25,color='#18627e',edgecolor='white')
figure('hist','Distribution of completed delivery times','Delivery time (min)','Shipments')
for lane,g in df.groupby('lane'):
    plt.scatter(g.km,g.cost_inr,s=7,alpha=.28,label=lane)
plt.legend(ncol=4,fontsize=8)
figure('scatter','Distance and transport cost by lane','Planned distance (km)','Transport cost (INR)')
cols=['km','kg','peak','rain','actual_min','cost_inr','late_min']
corr=df[cols].corr()
fig,ax=plt.subplots(figsize=(7,5))
im=ax.imshow(corr,cmap='RdBu_r',vmin=-1,vmax=1)
ax.set_xticks(range(len(cols)),cols,rotation=35,ha='right')
ax.set_yticks(range(len(cols)),cols)
for i,j in np.ndindex(corr.shape):
    v=corr.iloc[i,j]
    ax.text(j,i,f'{v:.2f}',ha='center',va='center',color='white' if abs(v)>.65 else 'black')
fig.colorbar(im,ax=ax,shrink=.8)
ax.set_title('Pearson correlations across completed shipments',loc='left',weight='bold')
fig.tight_layout()
from common import OUT
fig.savefig(OUT/'correlation.png',dpi=150)
plt.close(fig)
segments=df.groupby(['lane','peak']).agg(shipments=('id','size'),on_time_pct=('on_time','mean'),
    avg_min=('actual_min','mean'),avg_cost=('cost_inr','mean')).reset_index()
segments.on_time_pct *=100
stats=df[cols].describe(percentiles=[.25,.5,.75,.9,.95]).T.rename_axis('variable').reset_index()
publish({'shipments':df,'monthly':month,'segments':segments,'statistics':stats,'correlations':corr.rename_axis('variable').reset_index()})
