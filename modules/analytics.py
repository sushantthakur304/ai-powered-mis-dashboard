import pandas as pd

ALIASES = {
 'revenue': ['revenue','sales','amount','net_sales','total_sales'],
 'quantity': ['quantity','qty','units','volume'],
 'order_id': ['order_id','transaction_id','invoice_id'],
 'date': ['order_date','date','transaction_date','invoice_date'],
 'product': ['product','product_name','item'],
 'category': ['category','product_category'],
 'region': ['region','area','state','territory'],
 'profit': ['profit','net_profit','margin_amount'],
}

def find_col(df, key):
    lower = {str(c).strip().lower(): c for c in df.columns}
    for alias in ALIASES[key]:
        if alias in lower: return lower[alias]
    return None

def compute_kpis(df: pd.DataFrame) -> dict:
    revenue_col, qty_col, order_col, date_col = (find_col(df,k) for k in ['revenue','quantity','order_id','date'])
    result = {'total_revenue': None, 'total_quantity': None, 'total_orders': None, 'aov': None,
              'revenue_growth_pct': None, 'monthly_revenue': pd.DataFrame(), 'available_fields': {}}
    result['available_fields'] = {'revenue': revenue_col, 'quantity': qty_col, 'order_id': order_col, 'date': date_col}
    if revenue_col:
        revenue = pd.to_numeric(df[revenue_col], errors='coerce')
        result['total_revenue'] = float(revenue.sum(min_count=1)) if revenue.notna().any() else None
    if qty_col:
        q = pd.to_numeric(df[qty_col], errors='coerce')
        result['total_quantity'] = float(q.sum(min_count=1)) if q.notna().any() else None
    if order_col: result['total_orders'] = int(df[order_col].nunique(dropna=True))
    elif len(df): result['total_orders'] = int(len(df))
    if result['total_revenue'] is not None and result['total_orders']:
        result['aov'] = result['total_revenue'] / result['total_orders']
    if revenue_col and date_col:
        temp = pd.DataFrame({'date': pd.to_datetime(df[date_col], errors='coerce'), 'revenue': pd.to_numeric(df[revenue_col], errors='coerce')}).dropna()
        if not temp.empty:
            monthly = temp.assign(month=temp.date.dt.to_period('M').astype(str)).groupby('month', as_index=False).revenue.sum()
            result['monthly_revenue'] = monthly
            if len(monthly) >= 2 and monthly.revenue.iloc[-2] != 0:
                result['revenue_growth_pct'] = float((monthly.revenue.iloc[-1]/monthly.revenue.iloc[-2]-1)*100)
    for key in ['product','category','region']:
        col = find_col(df,key)
        if col and revenue_col:
            result[key+'_performance'] = (df.assign(_revenue=pd.to_numeric(df[revenue_col],errors='coerce'))
                .groupby(col, dropna=False)._revenue.sum().sort_values(ascending=False).rename('revenue').reset_index())
    return result

def apply_filters(df, date_range=None, category=None, region=None):
    out = df.copy()
    dcol, ccol, rcol = find_col(out,'date'), find_col(out,'category'), find_col(out,'region')
    if date_range and dcol:
        dates = pd.to_datetime(out[dcol], errors='coerce')
        start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
        out = out.loc[dates.between(start, end)]
    if category and ccol: out = out.loc[out[ccol].astype(str).isin(category)]
    if region and rcol: out = out.loc[out[rcol].astype(str).isin(region)]
    return out
