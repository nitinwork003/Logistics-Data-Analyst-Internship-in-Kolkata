"""Build the portable Power BI project from today's analysis outputs and its topic specification."""
from pathlib import Path
import base64
import hashlib
import json
import zlib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BI = ROOT/'power_bi'
spec = json.loads((BI/'spec.json').read_text())
table = 'Analysis'
report = BI/'Logistics.Report'
model = BI/'Logistics.SemanticModel'
definition = report/'definition'
base = 'https://developer.microsoft.com/json-schemas/fabric/item/'
def save(path, obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2),encoding='utf-8')
def schema(part):
    return {'$schema':base+part+'/schema.json'}
def rid(value):
    return hashlib.sha256(value.encode()).hexdigest()[:20]

frame = pd.read_csv(ROOT/'outputs'/spec['source'])
# An embedded CSV keeps the report portable across machines. Refresh imports this snapshot.
csv_bytes = frame.to_csv(index=False).encode('utf-8')
encoded = base64.b64encode(zlib.compress(csv_bytes)[2:-4]).decode()
source = 'Csv.Document(Binary.Decompress(Binary.FromText("'+encoded+'", BinaryEncoding.Base64), Compression.Deflate), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv])'
types, columns = [], []
for col in frame:
    typ = frame[col].dtype.kind
    mtype, dtype = ('Int64.Type','int64') if typ in 'iu' else ('type number','double') if typ=='f' else ('type text','string')
    types.append('{"'+col+'", '+mtype+'}')
    columns.append({'name':col,'dataType':dtype,'sourceColumn':col,'summarizeBy':'none'})
expression='Table.TransformColumnTypes(Table.PromoteHeaders('+source+', [PromoteAllScalars=true]), {'+', '.join(types)+'}, "en-US")'
measures=[{'name':name,'expression':expr,'formatString':fmt} for name,expr,fmt in spec['measures']]
save(model/'definition.pbism',{'version':'1.0','settings':{}})
save(model/'model.bim',{'name':'Logistics','compatibilityLevel':1567,'model':{'culture':'en-US','tables':[{'name':table,'columns':columns,'measures':measures,'partitions':[{'name':table,'mode':'import','source':{'type':'m','expression':expression}}]}],'defaultPowerBIDataSourceVersion':'powerBI_V3'}})
save(BI/'Logistics.pbip',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':'Logistics.Report'}}],'settings':{'enableAutoRecovery':True}})
save(report/'definition.pbir',{**schema('report/definitionProperties/2.0.0'),'version':'4.0','datasetReference':{'byPath':{'path':'../Logistics.SemanticModel'}}})
save(definition/'version.json',{**schema('report/definition/versionMetadata/1.0.0'),'version':'2.0.0'})
save(definition/'report.json',{**schema('report/definition/report/2.1.0'),'themeCollection':{}})
page = rid(spec['title'])
save(definition/'pages/pages.json',{**schema('report/definition/pagesMetadata/1.0.0'),'pageOrder':[page],'activePageName':page})
page_dir=definition/'pages'/page
save(page_dir/'page.json',{**schema('report/definition/page/2.0.0'),'name':page,'displayName':spec['title'],'displayOption':'FitToPage','width':1000,'height':580})
def field(kind, name):
    return {'field':{kind:{'Expression':{'SourceRef':{'Entity':table}},'Property':name}},'queryRef':table+'.'+name}
for i,(category,measure) in enumerate(spec['charts']):
    visual=rid(category+measure)
    query={'Category':{'projections':[field('Column',category)]},'Y':{'projections':[field('Measure',measure)]}}
    save(page_dir/'visuals'/visual/'visual.json',{**schema('report/definition/visualContainer/2.1.0'),'name':visual,'position':{'x':15+i*490,'y':35,'z':i,'height':490,'width':470,'tabOrder':i},'visual':{'visualType':'clusteredBarChart','query':{'queryState':query},'drillFilterOtherVisuals':True}})
(BI/'Measures.dax').write_text('\n\n'.join(m['name']+' = '+m['expression'] for m in measures))
