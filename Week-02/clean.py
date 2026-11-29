"""Validate completed shipments and make descriptive-only scaled variables."""
import pandas as pd

def clean(raw):
    unique = raw.drop_duplicates().copy()
    if unique.id.duplicated().any():
        raise ValueError('Conflicting shipment IDs require source review')
    unique['lane'] = unique.lane.str.strip().str.title()
    bad_km = ~unique.km.between(1, 80)
    missing_target = unique.actual_min.isna()
    rejected = unique[bad_km | missing_target].copy()
    rejected['reason'] = 'missing delivery outcome'
    rejected.loc[bad_km[rejected.index], 'reason'] = 'distance outside service area'
    valid = unique.loc[~(bad_km | missing_target)].copy()
    valid['kg_imputed'] = valid.kg.isna().astype(int)
    valid['kg'] = valid.kg.fillna(valid.groupby('lane').kg.transform('median'))
    valid['km_scaled'] = (valid.km - valid.km.min()) / (valid.km.max() - valid.km.min())
    valid['on_time'] = (valid.actual_min <= valid.promise_min).astype(int)
    valid['late_min'] = (valid.actual_min - valid.promise_min).clip(lower=0)
    return valid.reset_index(drop=True), rejected
