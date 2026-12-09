from pathlib import Path
import numpy as np, pandas as pd
rng=np.random.default_rng(304)
n=514
dates=pd.date_range('2025-01-01','2025-12-31',periods=n).date
months=pd.to_datetime(dates).month
base=rng.lognormal(mean=10.45,sigma=.55,size=n)
base=base * np.where(months==11,1.75,1.0)
revenue=np.round(base/base.sum()*27359111.31,2)
revenue[-1]=round(revenue[-1]+27359111.31-revenue.sum(),2)
products=np.array(['Laptop','Monitor','Keyboard','Mouse','Printer','Router'])
cats={'Laptop':'Computing','Monitor':'Computing','Keyboard':'Accessories','Mouse':'Accessories','Printer':'Office','Router':'Networking'}
regions=np.array(['North','South','East','West','Central'])
df=pd.DataFrame({'order_date':dates.astype(str),'order_id':[f'ORD-{i+1:04d}' for i in range(n)],'product':rng.choice(products,n),'category':None,'region':rng.choice(regions,n),'quantity':rng.integers(1,12,n).astype(float),'revenue':revenue,'profit':np.round(revenue*rng.uniform(.08,.24,n),2)})
df['category']=df['product'].map(cats)
df.loc[:10,'quantity']=np.nan
demo=pd.concat([df,df.iloc[[3,27,81,144,233,401]]],ignore_index=True)
Path('data').mkdir(exist_ok=True)
demo.to_csv('data/sample_sales.csv',index=False)
print('rows',len(demo),'unique',len(df),'revenue',round(df.revenue.sum(),2),'missing',int(demo.isna().sum().sum()),'duplicates',int(demo.duplicated().sum()))
