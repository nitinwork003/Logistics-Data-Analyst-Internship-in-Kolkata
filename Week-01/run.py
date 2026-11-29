from common import DATA, pd, plt, figure, publish

df = pd.read_csv(DATA/'shipments.csv')
by_lane = df.groupby('lane').agg(shipments=('id','size'), on_time_pct=('on_time','mean'),
    avg_cost=('cost_inr','mean'), p90_minutes=('actual_min',lambda x:x.quantile(.90)),
    total_cost=('cost_inr','sum')).reset_index()
by_lane['on_time_pct'] *= 100
by_lane['late_count'] = by_lane.lane.map(df[df.on_time==0].lane.value_counts()).fillna(0).astype(int)
by_lane['late_per_100'] = 100-by_lane.on_time_pct
by_lane.plot.barh(x='lane', y='late_per_100', color='#087e83', legend=False)
figure('service_gap','Missed promises by service area','Late deliveries per 100 shipments','')
publish({'shipments':df,'lane_baseline':by_lane})
