"""Additional EWQI7 validation. Run: python validation_extension.py DATASET.zip.
Spatial holdout uses a deterministic SHA-256 ranking of training post IDs, before outcomes.
QC and stable-coordinate retraining retain primary score weights to isolate model training effects.
Lower-bound screening is not a regulatory classification; zero-information records are not assessed.
"""
import sys,zipfile,hashlib,json
from pathlib import Path
import numpy as np,pandas as pd
from sklearn.ensemble import RandomForestRegressor
from scipy.special import xlogy
P=Path(__file__).resolve().parent
C=['BSK5','Hlorid','Sulfat','Amoniy','Nitrit','Nitrat','HSK','Fosfat']
R=np.array([3,100,120,.30*18.039/14.007,.010*46.005/14.007,.50*62.004/14.007,30,.050*94.971/30.974]); BANDS=np.array([.3,1,1.5,2,4,8]); REPS=30
with zipfile.ZipFile(sys.argv[1]) as z:
 d=pd.read_csv(z.open('observations.csv'),low_memory=False); f=pd.read_csv(z.open('quality_flags.csv'))
b=d.loc[d.Riverbas_Name.eq('Дон')].copy(); b['year']=pd.to_datetime(b.Controle_Date).dt.year;b['n_avail']=b[C].notna().sum(axis=1);b['flagged']=b.Record_ID.isin(f.loc[f.Parameter.isin(C),'Record_ID']);coord=b[['Post_ID','Latitude','Longitude']].drop_duplicates().groupby('Post_ID').size();b['stable']=b.Post_ID.isin(coord[coord.eq(1)].index)
assert (b[C].fillna(0)>=0).all().all()
train=b[b.n_avail.eq(8)&b.year.between(2006,2014)]; tests={'Historical':b[b.n_avail.eq(8)&b.year.between(2015,2018)],'Transition':b[b.n_avail.eq(8)&b.year.between(2019,2021)],'Recent':b[b.n_avail.eq(8)&b.year.ge(2022)]};recent=b[b.year.ge(2022)]; library=recent.loc[recent.n_avail.between(1,7),C].notna().to_numpy()

def entropy(a):
 z=(a-a.min(0))/(a.max(0)-a.min(0));p=z/z.sum(0);e=-xlogy(p,p).sum(0)/np.log(len(a));w=1-e;w[0]=0;return w/w.sum()
def fit(t):
 a=t[C].to_numpy(float);med=np.median(a,axis=0);rng=np.random.default_rng(20261206); masks=np.concatenate([np.ones_like(a,dtype=bool),library[rng.integers(len(library),size=len(a))],rng.random(a.shape)>.25]);v=np.tile(a,(3,1)); models=[]
 for j in range(8):
  keep=np.arange(8)!=j; X=np.column_stack([np.where(masks[:,keep],v[:,keep],med[keep]),masks[:,keep]]);rf=RandomForestRegressor(n_estimators=40,min_samples_leaf=5,max_features=.8,n_jobs=4,random_state=42+j);rf.fit(X,v[:,j]);models.append(rf)
 return med,models

def evaluate(t,models,w):
 a=t[C].to_numpy(float);n=len(a);v=np.tile(a,(REPS,1));rng=np.random.default_rng(12345); mask=library[rng.integers(len(library),size=(REPS,n))].reshape(-1,8);med,rf=models; truth=(v/R)@w; lower=np.where(mask,v/R,0)@w; coverage=mask@w; out=np.where(mask,v,med)
 for j,model in enumerate(rf):
  ix=~mask[:,j];keep=np.arange(8)!=j
  if ix.any():out[ix,j]=model.predict(np.column_stack([np.where(mask[ix][:,keep],v[ix][:,keep],med[keep]),mask[ix][:,keep]]))
 return truth,lower,{'Renormalisation':lower/coverage,'Median':(np.where(mask,v,med)/R)@w,'Random forest':(out/R)@w}
rows=[];bounds=[]
def summarize(config,t,models,w,tn,do_bounds=False):
 truth,lower,preds=evaluate(t,models,w);tc=np.searchsorted(BANDS,truth,side='left');assert np.all(lower<=truth+1e-10)
 for m,est in preds.items():
  err=est-truth;cl=np.searchsorted(BANDS,est,side='left');rows.append(dict(configuration=config,test=tn,method=m,n_test=len(t),test_posts=t.Post_ID.nunique(),MAE=np.abs(err).mean(),RMSE=np.sqrt(np.mean(err**2)),agreement=np.mean(cl==tc),underclassification=np.mean(cl<tc)))
 if do_bounds:
  for q in [1,2,4,8]:
   pos=truth>q; alarm=lower>q; bounds.append(dict(test=tn,threshold=q,instances=len(truth),positive=int(pos.sum()),lower_bound_alerts=int(alarm.sum()),false_alerts=int((alarm&~pos).sum()),sensitivity=alarm[pos].mean() if pos.any() else np.nan,alert_fraction=alarm.mean()))
primary_w=entropy(train[C].to_numpy(float));primary=fit(train)
for tn,t in tests.items():summarize('Primary replicated',t,primary,primary_w,tn,True)
qc=train[~train.flagged]; qcmodel=fit(qc)
for tn,t in tests.items():summarize('QC exclusion (fixed primary score)',t,qcmodel,primary_w,tn)
# For fair stable-ID comparison, both models evaluated on same stable test records.
st=train[train.stable];stmodel=fit(st)
for tn,t in tests.items():
 ts=t[t.stable]
 if len(ts):
  summarize('Primary on stable subset',ts,primary,primary_w,tn);summarize('Stable-coordinate training (fixed primary score)',ts,stmodel,primary_w,tn)
held=set(sorted(train.Post_ID.unique(),key=lambda x:hashlib.sha256(str(x).encode()).hexdigest())[:len(train.Post_ID.unique())//4]);tr=train[~train.Post_ID.isin(held)];te=tests['Historical'][tests['Historical'].Post_ID.isin(held)]; assert not set(tr.Post_ID)&set(te.Post_ID)
summarize('Spatial holdout (refitted score)',te,fit(tr),entropy(tr[C].to_numpy(float)),'Historical held IDs')
pd.DataFrame(rows).to_csv(P/'validation_extension.csv',index=False);pd.DataFrame(bounds).to_csv(P/'lower_bound_simulation.csv',index=False)
actual=recent.loc[recent.n_avail.between(1,7)].copy();mask=actual[C].notna().to_numpy();lb=np.where(mask,actual[C].to_numpy(float)/R,0)@primary_w
actual_out=actual[['Record_ID','Post_ID','Controle_Date']].copy();actual_out['retained_weight']=mask@primary_w;actual_out['lower_bound']=lb;actual_out.to_csv(P/'lower_bound_actual_partial.csv',index=False)
summary=pd.DataFrame([dict(threshold=q,partial_events=len(actual),lower_bound_alerts=int((lb>q).sum())) for q in [1,2,4,8]]);summary.to_csv(P/'lower_bound_actual_summary.csv',index=False)
meta={'training':len(train),'QC_training':len(qc),'stable_training':len(st),'stable_training_posts':int(st.Post_ID.nunique()),'spatial_training':len(tr),'spatial_training_posts':int(tr.Post_ID.nunique()),'held_ids':list(map(int,sorted(held))),'spatial_test':len(te),'spatial_test_posts':int(te.Post_ID.nunique()),'nonnegative_observations':True};(P/'validation_metadata.json').write_text(json.dumps(meta,indent=2));print(meta);print(pd.DataFrame(rows).query("method=='Random forest'").to_string(index=False));print(pd.DataFrame(bounds).to_string(index=False));print(summary)
