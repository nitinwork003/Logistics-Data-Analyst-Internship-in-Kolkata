"""Generate a repeatable, fictional booking feed. Distances are planned road km."""
from pathlib import Path
import numpy as np
import pandas as pd

def simulate():
    rng = np.random.default_rng(111824)
    rows = []
    lanes = ['Central', 'Howrah', 'Salt Lake', 'Barasat']
    for day, date in enumerate(pd.date_range('2026-01-01', periods=180)):
        count = rng.poisson(15 + 4 * (date.dayofweek >= 5) + 0.016 * day)
        for _ in range(count):
            lane = rng.choice(4, p=[.34, .24, .24, .18])
            km = round(max(2, rng.normal([9, 18, 14, 28][lane], 3)), 1)
            load = round(rng.lognormal(1.1, .55), 2)
            rain = int(rng.random() < (.16 + .001 * day))
            peak = int(rng.random() < .4)
            promise = [100, 145, 130, 170][lane]
            minutes = round(max(18, 32 + 3.1*km + 21*peak + 15*rain +
                                25*(lane == 1)*peak + 0.09*day + rng.normal(0, 14)), 1)
            cost = round(32 + 2.9*km + 2*load + 8*peak + 6*rain + rng.uniform(0, 12), 2)
            rows.append([f'K{len(rows)+1:05d}', date.date().isoformat(), lanes[lane],
                         km, load, peak, rain, promise, minutes, cost])
    df = pd.DataFrame(rows, columns='id date lane km kg peak rain promise_min actual_min cost_inr'.split())
    indices = rng.choice(len(df), 92, replace=False)
    df.loc[indices[:36], 'kg'] = np.nan
    df.loc[indices[36:46], 'km'] *= 100
    df.loc[indices[46:54], 'actual_min'] = np.nan
    df.loc[indices[54:84], 'lane'] = df.loc[indices[54:84], 'lane'].str.upper() + ' '
    return pd.concat([df, df.loc[indices[84:]]], ignore_index=True)

if __name__ == '__main__':
    simulate().to_csv(Path(__file__).resolve().parents[1]/'data/raw.csv', index=False)
