from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT/'data', ROOT/'outputs'
OUT.mkdir(exist_ok=True)
plt.rcParams.update({'figure.figsize':(8.3,3.6),'axes.spines.right':False,
                     'axes.spines.top':False,'axes.titlelocation':'left','font.size':10})
def figure(name, title, xlabel='', ylabel=''):
    plt.title(title, fontweight='bold', pad=10)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(OUT/(name+'.png'), dpi=150, bbox_inches='tight')
    plt.close()

def publish(tables):
    """Save transparent CSV outputs, execute topic SQL, and build filterable Excel sheets."""
    with sqlite3.connect(OUT/'analysis.sqlite') as db:
        for name, frame in tables.items():
            frame.to_sql(name, db, index=False, if_exists='replace')
            frame.to_csv(OUT/(name+'.csv'), index=False)
        queries = (ROOT/'analysis.sql').read_text().split(';')
        for i, query in enumerate(q for q in queries if q.strip()):
            tables['query_'+str(i+1)] = pd.read_sql_query(query, db)
    with pd.ExcelWriter(OUT/'Review.xlsx', engine='xlsxwriter') as writer:
        for name, frame in tables.items():
            frame.to_excel(writer, index=False, sheet_name=name)
            sheet = writer.sheets[name]
            sheet.freeze_panes(1, 1)
            sheet.autofilter(0,0,len(frame),len(frame.columns)-1)
            for i,col in enumerate(frame):
                sheet.set_column(i,i,min(52,max(len(col)+3,frame[col].astype(str).str.len().max()+2)))
