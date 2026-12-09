from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
from modules.data_upload import load_dataset, DataUploadError
from modules.data_cleaning import clean_dataset, profile_data
from modules.analytics import compute_kpis, apply_filters, find_col
from modules.ai_assistant import generate_insights
from modules.database import save_dataset, save_kpi_snapshot, regional_summary
from modules.exports import csv_bytes, excel_bytes, markdown_report

st.set_page_config(page_title='AI-Powered MIS Dashboard', page_icon='📊', layout='wide')
st.markdown("""<style>
.block-container{padding-top:1.5rem;max-width:1500px}
[data-testid="stMetric"]{background:#f7f9fc;padding:14px;border:1px solid #e5e7eb;border-radius:10px}
section[data-testid="stSidebar"]{border-right:1px solid #e5e7eb}
</style>""",unsafe_allow_html=True)
st.title('AI-Powered MIS Dashboard')
st.caption('Business decision support · CSV/Excel ingestion · data quality · KPI analytics · statistical insights')
for key, value in [('raw_df',None),('clean_df',None),('audit',None),('dataset_id',None)]:
    if key not in st.session_state: st.session_state[key]=value
with st.sidebar:
    st.header('Data source')
    if st.button('Load Simulated Demo Dataset',use_container_width=True):
        if not Path('data/sample_sales.csv').exists():
            import generate_sample  # creates deterministic simulated demo data
        st.session_state.raw_df=pd.read_csv('data/sample_sales.csv')
        st.session_state.clean_df=None; st.session_state.audit=None; st.session_state.dataset_id=None
    uploaded=st.file_uploader('Upload CSV or Excel',type=['csv','xlsx','xls'])
    if uploaded:
        try:
            st.session_state.raw_df=load_dataset(uploaded,uploaded.name)
            st.session_state.clean_df=None; st.session_state.audit=None
        except DataUploadError as e: st.error(str(e))
    st.divider()
    st.caption('Demo data is simulated and is not actual company or customer information.')
if st.session_state.raw_df is None:
    st.info('Load the simulated demo dataset or upload a CSV/Excel file to begin.')
    st.stop()
raw=st.session_state.raw_df
pages=['Executive Dashboard','Data Upload & Schema','Data Cleaning & Quality','Interactive Visuals','AI BI Assistant','Export & Reports','Database & Audit']
page=st.sidebar.radio('Workspace',pages)
if page=='Data Upload & Schema':
    st.header('Data Upload & Schema')
    st.write(f'**Rows:** {len(raw):,} · **Columns:** {len(raw.columns)}')
    st.dataframe(raw.head(100),use_container_width=True)
    st.subheader('Detected schema')
    st.dataframe(pd.DataFrame({'Column':raw.columns,'Data type':[str(x) for x in raw.dtypes],'Missing':[int(x) for x in raw.isna().sum()]}),use_container_width=True)
    st.json(profile_data(raw))
elif page=='Data Cleaning & Quality':
    st.header('Data Cleaning & Quality')
    st.write('Cleaning operates on a deep copy. The uploaded raw dataset is preserved in memory.')
    st.json(profile_data(raw))
    if st.button('Run non-destructive cleaning',type='primary'):
        st.session_state.clean_df,st.session_state.audit=clean_dataset(raw)
    if st.session_state.audit:
        a=st.session_state.audit
        c1,c2,c3=st.columns(3); c1.metric('Rows before',a['before']['rows']); c2.metric('Rows after',a['after']['rows']); c3.metric('Duplicates removed',a['before']['duplicate_rows'])
        st.subheader('Cleaning actions')
        for item in a['actions']: st.write('• '+item)
        st.write('**After cleaning profile**'); st.json(a['after'])
        if st.button('Save cleaned dataset & log to SQLite'):
            st.session_state.dataset_id=save_dataset(st.session_state.clean_df,a,filename='uploaded_or_demo_dataset')
            st.success(f"Saved dataset and cleaning audit. Dataset ID: {st.session_state.dataset_id}")
elif page in ['Executive Dashboard','Interactive Visuals','AI BI Assistant','Export & Reports','Database & Audit']:
    if st.session_state.clean_df is None:
        st.session_state.clean_df,st.session_state.audit=clean_dataset(raw)
    df=st.session_state.clean_df
    with st.sidebar:
        st.subheader('Filters')
        dcol=find_col(df,'date'); ccol=find_col(df,'category'); rcol=find_col(df,'region')
        date_range=None
        if dcol:
            d=pd.to_datetime(df[dcol],errors='coerce').dropna()
            if not d.empty:
                chosen=st.date_input('Date range',(d.min().date(),d.max().date()))
                if isinstance(chosen,tuple) and len(chosen)==2: date_range=chosen
        cats=st.multiselect('Category',sorted(df[ccol].dropna().astype(str).unique())) if ccol else None
        regs=st.multiselect('Region',sorted(df[rcol].dropna().astype(str).unique())) if rcol else None
    filtered=apply_filters(df,date_range,cats or None,regs or None)
    k=compute_kpis(filtered); ai=generate_insights(filtered)
    if page=='Executive Dashboard':
        st.header('Executive Dashboard')
        a,b,c,d=st.columns(4)
        a.metric('Total Revenue',f"₹{k['total_revenue']:,.2f}" if k['total_revenue'] is not None else 'N/A')
        b.metric('Orders',f"{k['total_orders']:,}" if k['total_orders'] is not None else 'N/A')
        c.metric('Quantity',f"{k['total_quantity']:,.0f}" if k['total_quantity'] is not None else 'N/A')
        d.metric('Average Order Value',f"₹{k['aov']:,.2f}" if k['aov'] is not None else 'N/A')
        monthly=k['monthly_revenue']
        if not monthly.empty: st.plotly_chart(px.line(monthly,x='month',y='revenue',markers=True,title='Monthly Revenue Trend'),use_container_width=True)
        left,right=st.columns(2)
        for col,key,title in [(left,'category_performance','Revenue by Category'),(right,'region_performance','Revenue by Region')]:
            if key in k: col.plotly_chart(px.bar(k[key],x=k[key].columns[0],y='revenue',title=title),use_container_width=True)
        st.subheader('Data preview'); st.dataframe(filtered.head(20),use_container_width=True)
    elif page=='Interactive Visuals':
        st.header('Interactive Visuals')
        monthly=k['monthly_revenue']
        if not monthly.empty: st.plotly_chart(px.bar(monthly,x='month',y='revenue',title='Monthly Revenue'),use_container_width=True)
        for key in ['product_performance','category_performance','region_performance']:
            if key in k: st.plotly_chart(px.bar(k[key],x=k[key].columns[0],y='revenue',title=key.replace('_',' ').title()),use_container_width=True)
    elif page=='AI BI Assistant':
        st.header('AI Business Intelligence Assistant')
        st.warning('Statistical decision-support only. Findings describe patterns in the loaded data and do not establish causes.')
        st.caption(ai['method'])
        for note in ai['insights']: st.write('• '+note)
        if ai['anomalies']: st.dataframe(pd.DataFrame(ai['anomalies']),use_container_width=True)
        else: st.info('No potential monthly revenue anomalies detected with the configured rules, or insufficient monthly history.')
    elif page=='Export & Reports':
        st.header('Export & Reports')
        st.download_button('Download cleaned CSV',csv_bytes(df),'cleaned_dataset.csv','text/csv')
        st.download_button('Download cleaned Excel',excel_bytes(df),'cleaned_dataset.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        report=markdown_report(k,ai['insights'])
        st.download_button('Download executive summary (Markdown)',report,'executive_summary.md','text/markdown')
        st.download_button('Download executive summary (HTML)',f'<html><body><pre>{report}</pre></body></html>','executive_summary.html','text/html')
    elif page=='Database & Audit':
        st.header('Database & Audit')
        st.write('SQLite schema stores dataset metadata, cleaning logs, normalized sales fields and KPI snapshots.')
        if st.button('Archive current dataset and KPI snapshot'):
            did=save_dataset(df,st.session_state.audit or {},'dashboard_dataset')
            save_kpi_snapshot(did,k,ai['insights']); st.session_state.dataset_id=did
            st.success(f'Archived as dataset ID {did}.')
        try: st.dataframe(regional_summary(),use_container_width=True)
        except Exception as e: st.caption(f'No saved database records yet: {e}')
