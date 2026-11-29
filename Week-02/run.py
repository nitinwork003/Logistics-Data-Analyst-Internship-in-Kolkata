from common import DATA, pd, plt, figure, publish
from clean import clean

raw = pd.read_csv(DATA/'raw.csv')
df, rejected = clean(raw)
unique = raw.drop_duplicates()
audit = pd.DataFrame([
    ('Exact duplicate', len(raw)-len(unique),'Remove repeated copy'),
    ('Lane spelling', (unique.lane!=unique.lane.str.strip().str.title()).sum(),'Trim and title-case'),
    ('Distance outside 1–80 km', (rejected.reason=='distance outside service area').sum(),'Quarantine'),
    ('Missing outcome', (rejected.reason=='missing delivery outcome').sum(),'Quarantine'),
    ('Missing weight', df.kg_imputed.sum(),'Fill with retained lane median')],columns=['issue','affected','treatment'])
audit.plot.barh(x='issue',y='affected',legend=False,color='#087e83')
figure('quality','Audit of the incoming shipment file','Affected records','')
publish({'raw':raw,'shipments':df,'quarantine':rejected,'audit':audit})
