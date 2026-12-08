"""Descriptive selection audit and paired cluster comparisons from saved post-level MAE."""
import argparse, zipfile, pathlib, numpy as np, pandas as pd
p=argparse.ArgumentParser();p.add_argument('dataset');p.add_argument('post_errors');p.add_argument('output');a=p.parse_args();out=pathlib.Path(a.output);out.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(a.dataset) as z: d=pd.read_csv(z.open('observations.csv'),low_memory=False)
cols=['BSK5','Hlorid','Sulfat','Amoniy','Nitrit','Nitrat','HSK','Fosfat'];b=d[d.Riverbas_Name.eq('Дон')].copy();b['year']=pd.to_datetime(b.Controle_Date).dt.year;b['n_inputs']=b[cols].notna().sum(axis=1);b['status']=np.select([b.n_inputs.eq(8),b.n_inputs.eq(0)],['complete','none'],default='partial');recent=b[b.year.ge(2022)];train=b[b.year.between(2006,2014)&b.n_inputs.eq(8)]
for keys,name in [(['year','status'],'recent_by_year'),(['Post_ID','status'],'recent_by_post')]: recent.groupby(keys).size().unstack(fill_value=0).to_csv(out/(name+'.csv'))
rows=[]
for status,s in recent.groupby('status'):
 for c in ['BSK5','HSK']:
  x=s[c].dropna(); rows.append(dict(status=status,events=len(s),posts=s.Post_ID.nunique(),parameter=c,n_observed=len(x),median=x.median(),q25=x.quantile(.25),q75=x.quantile(.75)))
pd.DataFrame(rows).to_csv(out/'recent_selection.csv',index=False)
complete=set(recent.loc[recent.status.eq('complete'),'Post_ID']);partial=set(recent.loc[recent.status.eq('partial'),'Post_ID']);print('complete/partial shared identifiers:',len(complete&partial))
errors=pd.read_csv(a.post_errors);errors['known']=errors.Post_ID.isin(train.Post_ID);rows=[]
for (period,method,known),s in errors.groupby(['period','method','known']): rows.append(dict(period=period,method=method,known_in_training=known,n=int(s.n.sum()),posts=len(s),MAE=np.average(s.MAE,weights=s.n)))
pd.DataFrame(rows).to_csv(out/'post_overlap_errors.csv',index=False)
# Resample paired station-level mean differences with event-count weighting. Same fixed masks and models.
rows=[]
for period in ['Historical','Transition','Recent']:
 s=errors[errors.period.eq(period)];v=s.pivot(index='Post_ID',columns='method',values='MAE');n=s.groupby('Post_ID').n.first().reindex(v.index).to_numpy();assert s.groupby('Post_ID').n.nunique().eq(1).all();draw=np.random.default_rng(777).integers(len(v),size=(2000,len(v)));den=n[draw].sum(1)
 for base in ['RF-B','Ridge']:
  delta=(v[base]-v['RF-C']).to_numpy();dist=(n*delta)[draw].sum(1)/den;rows.append(dict(period=period,baseline=base,posts=len(v),n=n.sum(),MAE_reduction=np.average(delta,weights=n),p025=np.quantile(dist,.025),p975=np.quantile(dist,.975)))
pd.DataFrame(rows).to_csv(out/'additional_bootstrap.csv',index=False);print(pd.DataFrame(rows).to_string(index=False))
