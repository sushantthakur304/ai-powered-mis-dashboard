import sqlite3, json
from pathlib import Path
import pandas as pd

SCHEMA = '''
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS datasets(dataset_id INTEGER PRIMARY KEY AUTOINCREMENT, file_name TEXT NOT NULL, uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, row_count INTEGER NOT NULL, column_count INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS cleaning_logs(log_id INTEGER PRIMARY KEY AUTOINCREMENT, dataset_id INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, audit_json TEXT NOT NULL, FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS sales_records(record_id INTEGER PRIMARY KEY AUTOINCREMENT, dataset_id INTEGER NOT NULL, order_date TEXT, order_id TEXT, product TEXT, category TEXT, region TEXT, quantity REAL, revenue REAL, profit REAL, extra_json TEXT, FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS kpi_snapshots(snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT, dataset_id INTEGER NOT NULL, computed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, filter_summary TEXT NOT NULL, total_revenue REAL, total_orders INTEGER, total_quantity REAL, aov REAL, growth_pct REAL, insights_text TEXT, FOREIGN KEY(dataset_id) REFERENCES datasets(dataset_id) ON DELETE CASCADE);
'''

def connect(db_path='database/mis_database.db'):
    p=Path(db_path); p.parent.mkdir(parents=True,exist_ok=True)
    con=sqlite3.connect(p); con.execute('PRAGMA foreign_keys=ON'); con.executescript(SCHEMA); return con

def _pick(df, candidates):
    m={str(c).lower():c for c in df.columns}
    for x in candidates:
        if x in m:return m[x]
    return None

def save_dataset(df, audit, filename='uploaded_dataset', db_path='database/mis_database.db'):
    con=connect(db_path)
    try:
        cur=con.execute('INSERT INTO datasets(file_name,row_count,column_count) VALUES(?,?,?)',(filename,len(df),len(df.columns)))
        did=cur.lastrowid
        con.execute('INSERT INTO cleaning_logs(dataset_id,audit_json) VALUES(?,?)',(did,json.dumps(audit,default=str)))
        cols={k:_pick(df,v) for k,v in {'date':['order_date','date','transaction_date'],'order':['order_id','transaction_id','invoice_id'],'product':['product','product_name','item'],'category':['category','product_category'],'region':['region','area','state'],'quantity':['quantity','qty','units'],'revenue':['revenue','sales','amount','net_sales'],'profit':['profit','net_profit']}.items()}
        rows=[]
        for _,r in df.iterrows():
            known={c for c in cols.values() if c is not None}
            extra={str(c): (None if pd.isna(r[c]) else r[c]) for c in df.columns if c not in known}
            val=lambda k: None if cols[k] is None or pd.isna(r[cols[k]]) else str(r[cols[k]])
            num=lambda k: None if cols[k] is None or pd.isna(r[cols[k]]) else float(r[cols[k]])
            rows.append((did,val('date'),val('order'),val('product'),val('category'),val('region'),num('quantity'),num('revenue'),num('profit'),json.dumps(extra,default=str)))
        con.executemany('INSERT INTO sales_records(dataset_id,order_date,order_id,product,category,region,quantity,revenue,profit,extra_json) VALUES(?,?,?,?,?,?,?,?,?,?)',rows)
        con.commit(); return did
    finally: con.close()

def save_kpi_snapshot(dataset_id, kpis, insights, db_path='database/mis_database.db'):
    con=connect(db_path)
    try:
        con.execute('INSERT INTO kpi_snapshots(dataset_id,filter_summary,total_revenue,total_orders,total_quantity,aov,growth_pct,insights_text) VALUES(?,?,?,?,?,?,?,?)',
          (dataset_id,'All rows',kpis.get('total_revenue'),kpis.get('total_orders'),kpis.get('total_quantity'),kpis.get('aov'),kpis.get('revenue_growth_pct'),json.dumps(insights)))
        con.commit()
    finally: con.close()

def regional_summary(db_path='database/mis_database.db'):
    con=connect(db_path)
    try:return pd.read_sql_query("SELECT region, SUM(revenue) AS revenue, COUNT(*) AS records FROM sales_records WHERE region IS NOT NULL GROUP BY region ORDER BY revenue DESC",con)
    finally:con.close()
