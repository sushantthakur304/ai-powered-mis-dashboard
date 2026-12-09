from io import BytesIO
import pandas as pd

def csv_bytes(df): return df.to_csv(index=False).encode('utf-8-sig')
def excel_bytes(df):
    b=BytesIO()
    with pd.ExcelWriter(b,engine='openpyxl') as w: df.to_excel(w,index=False,sheet_name='Cleaned Data')
    return b.getvalue()
def markdown_report(kpis, insights):
    lines=['# AI-Powered MIS Dashboard — Executive Summary','',f"- Total revenue: {kpis.get('total_revenue')}",f"- Orders: {kpis.get('total_orders')}",f"- Quantity: {kpis.get('total_quantity')}",f"- Average order value: {kpis.get('aov')}",'','## Data-grounded observations']
    lines += [f'- {x}' for x in insights]
    lines += ['', '> This is decision-support output based on the loaded dataset. Verify source records before making business decisions.']
    return '\n'.join(lines)
