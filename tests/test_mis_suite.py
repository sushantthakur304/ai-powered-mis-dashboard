import io
import pandas as pd
import pytest
from modules.data_upload import load_dataset, DataUploadError
from modules.data_cleaning import clean_dataset
from modules.analytics import compute_kpis, apply_filters
from modules.ai_assistant import detect_anomalies, generate_insights
from modules.database import save_dataset, save_kpi_snapshot, regional_summary
from modules.exports import csv_bytes, excel_bytes, markdown_report

@pytest.fixture
def sales():
    return pd.DataFrame({'order_date':['2025-01-01','2025-02-01','2025-03-01','2025-04-01'],
      'order_id':['1','2','3','4'],'product':['A','B','A','C'],'category':['X','Y','X','Z'],
      'region':['North','South','North','West'],'quantity':[2,3,None,4],
      'revenue':[100.,200.,300.,400.],'profit':[10.,20.,30.,40.]})

def test_tc01_csv_upload():
    assert len(load_dataset(io.BytesIO(b'order_id,revenue\n1,10\n'),'x.csv'))==1

def test_tc02_excel_upload(tmp_path,sales):
    p=tmp_path/'x.xlsx'; sales.to_excel(p,index=False)
    assert len(load_dataset(p,'x.xlsx'))==4

def test_tc03_reject_unsupported():
    with pytest.raises(DataUploadError): load_dataset(io.BytesIO(b'x'),'x.json')

def test_tc04_reject_empty():
    with pytest.raises(DataUploadError): load_dataset(io.BytesIO(b''),'x.csv')

def test_tc05_cleaning_non_destructive_and_duplicates(sales):
    raw=pd.concat([sales,sales.iloc[[0]]],ignore_index=True); original=raw.copy(deep=True)
    clean,audit=clean_dataset(raw); pd.testing.assert_frame_equal(raw,original)
    assert len(clean)==4 and audit['before']['duplicate_rows']==1
    assert clean.quantity.isna().sum()==0

def test_tc06_kpi_formulas(sales):
    k=compute_kpis(sales)
    assert k['total_revenue']==1000 and k['total_orders']==4
    assert k['aov']==250 and k['total_quantity']==9

def test_tc07_missing_column_safeguard():
    k=compute_kpis(pd.DataFrame({'customer':['a','b']}))
    assert k['total_revenue'] is None and k['monthly_revenue'].empty

def test_tc08_filters(sales):
    out=apply_filters(sales,('2025-02-01','2025-03-31'),['X'],None)
    assert len(out)==1 and out.iloc[0].order_id=='3'

def test_tc09_anomaly_detection():
    m=pd.DataFrame({'month':['Jan','Feb','Mar','Apr','May','Jun'],'revenue':[100,101,99,102,100,500]})
    assert any(x['month']=='Jun' for x in detect_anomalies(m))

def test_tc10_sqlite_crud_and_group_by(tmp_path,sales):
    db=tmp_path/'test.db'; clean,audit=clean_dataset(sales)
    did=save_dataset(clean,audit,'test.csv',str(db)); k=compute_kpis(clean)
    save_kpi_snapshot(did,k,generate_insights(clean)['insights'],str(db))
    summary=regional_summary(str(db))
    assert did==1 and set(summary.region)=={'North','South','West'}

def test_tc11_exports(sales):
    assert b'order_id' in csv_bytes(sales)
    assert excel_bytes(sales)[:2]==b'PK'
    assert 'Executive Summary' in markdown_report(compute_kpis(sales),['Test insight'])

def test_tc12_ai_grounding(sales):
    result=generate_insights(sales)
    assert result['method'].startswith('Deterministic') and result['insights']
