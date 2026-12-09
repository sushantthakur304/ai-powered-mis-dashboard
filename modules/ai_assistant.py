import pandas as pd
from .analytics import compute_kpis

def detect_anomalies(monthly: pd.DataFrame):
    if monthly is None or monthly.empty or len(monthly) < 4: return []
    vals = pd.to_numeric(monthly['revenue'], errors='coerce').dropna()
    if len(vals) < 4: return []
    mean, std = vals.mean(), vals.std(ddof=0)
    q1, q3 = vals.quantile(.25), vals.quantile(.75)
    iqr = q3-q1
    alerts=[]
    for idx, value in vals.items():
        z = (value-mean)/std if std else 0
        iqr_flag = value < q1-1.5*iqr or value > q3+1.5*iqr
        if abs(z) >= 2 or iqr_flag:
            alerts.append({'month': str(monthly.loc[idx,'month']), 'revenue': float(value), 'z_score': float(z), 'iqr_flag': bool(iqr_flag)})
    return alerts

def generate_insights(df: pd.DataFrame):
    k = compute_kpis(df); notes=[]
    if k['total_revenue'] is not None: notes.append(f"Recorded revenue totals {k['total_revenue']:,.2f} across the loaded records.")
    if k['total_orders'] is not None: notes.append(f"The dataset contains {k['total_orders']:,} distinct orders/transactions (based on the detected order field when available).")
    if k['aov'] is not None: notes.append(f"Average order value is {k['aov']:,.2f}.")
    if k['revenue_growth_pct'] is not None:
        direction = 'increased' if k['revenue_growth_pct'] >= 0 else 'decreased'
        notes.append(f"Revenue {direction} by {abs(k['revenue_growth_pct']):.2f}% between the last two available months.")
    alerts = detect_anomalies(k['monthly_revenue'])
    for a in alerts:
        notes.append(f"Potential unusual monthly revenue in {a['month']}: {a['revenue']:,.2f} (z-score {a['z_score']:.2f}; IQR flag: {a['iqr_flag']}). Investigate source transactions before acting.")
    if not notes: notes.append('No standard revenue or order fields were detected. Review the schema mapping before interpreting this dataset.')
    return {'insights': notes, 'anomalies': alerts, 'method': 'Deterministic statistical analysis; no generative model is called.'}
