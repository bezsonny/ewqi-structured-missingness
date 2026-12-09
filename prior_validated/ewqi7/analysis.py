"""Seven-parameter reference-ratio EWQI (BOD5 as auxiliary predictor only); run with dataset ZIP path.
Seven reference values checked against DSTU 4808:2007 table 1. BOD5 is not scored:
https://dspace.nuft.edu.ua/server/api/core/bitstreams/c6a31635-c65c-45cd-a7bb-52fc39d2ebe5/content
BOD5 has zero weight and is used only as an auxiliary predictor. The placeholder 3 is not a DSTU BOD5 threshold. Primary standard: https://zakon.isu.net.ua/sites/default/files/pdf/dzherela_centralizovanogo_pitnog-3-27990.pdf
"""
import sys,zipfile,json,hashlib
from pathlib import Path
import numpy as np,pandas as pd
from scipy.special import xlogy
from scipy.stats import spearmanr
# Stabilize rank ties only: round Spearman inputs to 10 decimal places.
# EWQI, predictions and primary error metrics retain full precision.
from sklearn.ensemble import RandomForestRegressor
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parent
cols=['BSK5','Hlorid','Sulfat','Amoniy','Nitrit','Nitrat','HSK','Fosfat']
labels=['BOD5','Chloride','Sulfate','Ammonium','Nitrite','Nitrate','COD','Phosphate']
ref=np.array([3,100,120,.30*18.039/14.007,.010*46.005/14.007,.50*62.004/14.007,30,.050*94.971/30.974])
with zipfile.ZipFile(sys.argv[1]) as z:
 d=pd.read_csv(z.open('observations.csv'),low_memory=False); flags=pd.read_csv(z.open('quality_flags.csv')); sha=hashlib.sha256(z.read('observations.csv')).hexdigest()
b=d[d.Riverbas_Name.eq('Дон')].copy();b['year']=pd.to_datetime(b.Controle_Date).dt.year;b['available']=b[cols].notna().sum(1);b['complete']=b.available.eq(8);b['flagged']=b.Record_ID.isin(set(flags.loc[flags.Parameter.isin(cols),'Record_ID']))
coord=b[['Post_ID','Latitude','Longitude']].drop_duplicates().groupby('Post_ID').size();b['stable']=b.Post_ID.isin(coord[coord.eq(1)].index)
b['available7']=b[cols[1:]].notna().sum(1);b.groupby('year').agg(records=('Record_ID','size'),complete7=('available7',lambda x:(x==7).sum()),empty7=('available7',lambda x:(x==0).sum())).to_csv(P/'coverage7.csv');recent=b[b.year.ge(2022)];masks=recent.loc[recent.available.between(1,7),cols].notna().to_numpy()
pd.Series([''.join(map(str,row.astype(int))) for row in masks]).value_counts().rename_axis('availability_pattern').rename('count').to_csv(P/'empirical_masks.csv')
cov=b.groupby('year').agg(records=('Record_ID','size'),posts=('Post_ID','nunique'),complete=('complete','sum'),empty=('available',lambda x:(x==0).sum()),partial=('available',lambda x:x.between(1,7).sum()));cov.to_csv(P/'coverage.csv')
train=b[b.complete & b.year.between(2006,2014)];hist=b[b.complete & b.year.between(2015,2018)];modern=b[b.complete & b.year.ge(2022)]
ids=sorted(train.Post_ID.unique());held=set(sorted(ids,key=lambda x:hashlib.sha256(str(x).encode()).hexdigest())[:max(1,len(ids)//4)])
results=[];weights=[];sizes=[];omissions=[];coverage=[];bootstrap=[]; param_errors=[];risk=[];thresholds=np.array([.3,1,1.5,2,4,8]);reps=30

def run(name,train,testsets):
 tr=train[cols].to_numpy(float);lo,hi=tr.min(0),tr.max(0);norm=(tr-lo)/(hi-lo);p=norm/norm.sum(0);e=-xlogy(p,p).sum(0)/np.log(len(tr));w=(1-e)/(1-e).sum();w[0]=0;w/=w.sum();med=np.median(tr,axis=0)
 weights.extend(dict(configuration=name,parameter=c,reference=r,weight=ww,train_min=l,train_max=h) for c,r,ww,l,h in zip(cols,ref,w,lo,hi))
 rng=np.random.default_rng(20261206);mm=np.concatenate([np.ones_like(tr,dtype=bool),masks[rng.integers(len(masks),size=len(tr))],rng.random(tr.shape)>.25]);vals=np.tile(tr,(3,1));models=[]
 for j in range(8):
  sel=np.arange(8)!=j;X=np.column_stack([np.where(mm[:,sel],vals[:,sel],med[sel]),mm[:,sel]]);model=RandomForestRegressor(n_estimators=40,min_samples_leaf=5,max_features=.8,n_jobs=4,random_state=42+j);model.fit(X,vals[:,j]);models.append(model)
 for tn,test in testsets.items():
  te=test[cols].to_numpy(float);n=len(te)
  if not n:continue
  sizes.append(dict(configuration=name,test=tn,train_n=len(tr),train_posts=train.Post_ID.nunique(),test_n=n,test_posts=test.Post_ID.nunique(),overlap_posts=len(set(train.Post_ID)&set(test.Post_ID))))
  rng=np.random.default_rng(12345);emp=masks[rng.integers(len(masks),size=(reps,n))];k=(~emp).sum(2);rnd=np.argsort(np.argsort(rng.random(emp.shape),axis=2),axis=2)>=k[:,:,None];q=te/ref;truth0=q@w
  for j in range(8):
   err=(truth0-q[:,j]*w[j])/(1-w[j])-truth0;omissions.append(dict(configuration=name,test=tn,parameter=cols[j],weight=w[j],MAE=np.abs(err).mean(),bias=err.mean()))
  for scenario,mm in [('Empirical',emp),('Matched random',rnd)]:
   mask=mm.reshape(-1,8);v=np.tile(te,(reps,1));truth=np.tile(truth0,reps);avail=mask@w;obs=mask.mean(1);tc=np.searchsorted(thresholds,truth,side='left')
   preds={'Renormalisation':np.where(mask,v/ref,0)@w/avail,'Median':(np.where(mask,v,med)/ref)@w};out=np.where(mask,v,med)
   for j,model in enumerate(models):
    ix=~mask[:,j];sel=np.arange(8)!=j
    if ix.any():
     X=np.column_stack([np.where(mask[ix][:,sel],v[ix][:,sel],med[sel]),mask[ix][:,sel]]);out[ix,j]=model.predict(X)
   preds['Random forest']=(out/ref)@w
   for j in range(8):
    ix=~mask[:,j]
    if ix.any():
     for method,estimate in [('Median',np.full(ix.sum(),med[j])),('Random forest',out[ix,j])]:
      error=estimate-v[ix,j];param_errors.append(dict(test=tn,scenario=scenario,parameter=cols[j],method=method,n=int(ix.sum()),MAE=np.abs(error).mean(),RMSE=np.sqrt(np.mean(error**2)),bias=error.mean(),MAE_ref=np.abs(error).mean()/ref[j]))
   # Paired cluster bootstrap of test-station means, conditional on fitted model and simulated masks.
   if name=='Primary' and tn in ['Historical','Recent']:
    boots=np.random.default_rng(777); unique,ixsite=np.unique(test.Post_ID.to_numpy(),return_inverse=True); counts=np.bincount(ixsite); draw=boots.integers(len(unique),size=(2000,len(unique))); den=counts[draw].sum(1)
    for baseline in ['Renormalisation','Median']:
     delta=(np.abs(preds[baseline]-truth)-np.abs(preds['Random forest']-truth)).reshape(reps,n).mean(0); sums=np.bincount(ixsite,weights=delta); dist=sums[draw].sum(1)/den
     bootstrap.append(dict(test=tn,scenario=scenario,baseline=baseline,MAE_reduction=delta.mean(),cluster_boot_p025=np.quantile(dist,.025),cluster_boot_p975=np.quantile(dist,.975),stations=len(unique)))
   for method,pred in preds.items():
    err=pred-truth;ae=np.abs(err);cl=np.searchsorted(thresholds,pred,side='left');rep=ae.reshape(reps,n).mean(1);severe=tc>=4
    results.append(dict(configuration=name,test=tn,scenario=scenario,method=method,n_test=n,repetitions=reps,missing_fraction=1-obs.mean(),MAE=ae.mean(),RMSE=np.sqrt(np.mean(err**2)),bias=err.mean(),P95_error=np.quantile(ae,.95),rep_MAE_p025=np.quantile(rep,.025),rep_MAE_p975=np.quantile(rep,.975),class_agreement=(cl==tc).mean(),underclassification=(cl<tc).mean(),severe_n=int(severe.sum()),severe_missed=(cl[severe]<4).mean() if severe.any() else np.nan,spearman_count=spearmanr(np.round(1-obs,10),np.round(ae,10)).statistic,spearman_weight=spearmanr(np.round(1-avail,10),np.round(ae,10)).statistic))
    if scenario=='Empirical':
     for c in sorted(set(np.round(masks@w,10))):
      ix=avail>=c-1e-9
      if ix.any():risk.append(dict(test=tn,method=method,cutoff=c,accepted=ix.mean(),MAE=ae[ix].mean(),P90=np.quantile(ae[ix],.9),under=(cl[ix]<tc[ix]).mean(),agreement=(cl[ix]==tc[ix]).mean(),severe_missed=(cl[ix&severe]<4).mean() if (ix&severe).any() else np.nan))
    for c in sorted(set(np.round(avail,10))):
     ix=np.isclose(avail,c,atol=6e-11,rtol=0);coverage.append(dict(configuration=name,test=tn,scenario=scenario,method=method,weighted_coverage=c,n=int(ix.sum()),MAE=ae[ix].mean(),P90_error=np.quantile(ae[ix],.9)))
 print(name,len(train),[(k,len(v)) for k,v in testsets.items()],flush=True)
run('Primary',train,{'Historical':hist,'Transition 2019-2021':b[b.complete & b.year.between(2019,2021)],'Recent':modern})
pd.DataFrame(param_errors).to_csv(P/'parameter_errors.csv',index=False);pd.DataFrame(risk).to_csv(P/'risk_coverage.csv',index=False)
pd.DataFrame(bootstrap).to_csv(P/'cluster_bootstrap.csv',index=False);res=pd.DataFrame(results);res.to_csv(P/'results.csv',index=False);pd.DataFrame(weights).to_csv(P/'weights.csv',index=False);pd.DataFrame(sizes).to_csv(P/'sample_sizes.csv',index=False);pd.DataFrame(omissions).to_csv(P/'single_parameter_omission.csv',index=False);pd.DataFrame(coverage).to_csv(P/'weighted_coverage_errors.csv',index=False)
pd.DataFrame({'parameter':cols,'label':labels,'reference':ref,'role':['Auxiliary predictor only; 3 is not a DSTU BOD5 threshold']+['EWQI7 denominator; DSTU 4808:2007 Table 1 class 2 upper bound (ion conversion where needed)']*7}).to_csv(P/'reference_values.csv',index=False)
meta=dict(observations_sha256=sha,dataset_records=len(d),don_records=len(b),don_posts=int(b.Post_ID.nunique()),recent_records=len(recent),recent_empty=int(recent.available.eq(0).sum()),recent_complete=len(modern),recent_partial=len(masks),train_flagged=int(train.flagged.sum()),hist_flagged=int(hist.flagged.sum()),recent_flagged=int(modern.flagged.sum()),held_out_ids=list(map(int,sorted(held))));(P/'metadata.json').write_text(json.dumps(meta,indent=2))
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def save(fig,name):
 fig.tight_layout();fig.savefig(P/(name+'.png'),dpi=300,bbox_inches='tight');fig.savefig(P/(name+'.svg'),bbox_inches='tight');plt.close(fig)
fig,ax=plt.subplots(figsize=(8,3.8));ax.bar(cov.index,cov.complete,label='Complete (8/8)');ax.bar(cov.index,cov.partial,bottom=cov.complete,label='Partial (1–7/8)');ax.bar(cov.index,cov['empty'],bottom=cov.complete+cov.partial,label='None (0/8)');ax.set(xlabel='Year (2026 through 28 July)',ylabel='Sampling-event records');ax.legend(frameon=False,ncol=3,loc='upper center',bbox_to_anchor=(.5,1.16));save(fig,'fig1_coverage')
fig,ax=plt.subplots(figsize=(6.4,3.8));ww=pd.DataFrame(weights).query("configuration=='Primary'").set_index('parameter').loc[cols,'weight'];order=np.argsort(ww.values);ax.barh(np.array(labels)[order],ww.values[order]*100);ax.set(xlabel='Entropy weight (%)');save(fig,'fig2_weights')
for tn in ['Historical','Recent']:
 rr=res[(res.configuration=='Primary')&(res.test==tn)];fig,ax=plt.subplots(figsize=(6.4,3.8));rr.pivot(index='method',columns='scenario',values='MAE').reindex(['Renormalisation','Median','Random forest']).plot.bar(ax=ax,rot=0);ax.set(ylabel='MAE (EWQI7)',xlabel='');ax.legend(frameon=False);save(fig,'fig3_'+tn.lower()+'_mae')
fig,ax=plt.subplots(figsize=(6.4,3.8));rr=res[(res.configuration=='Primary')&(res.scenario=='Empirical')&res.test.isin(['Historical','Recent'])];rr.pivot(index='method',columns='test',values='class_agreement').reindex(['Renormalisation','Median','Random forest']).mul(100).plot.bar(ax=ax,rot=0);ax.set(ylabel='Index-class agreement (%)',xlabel='',ylim=(0,100));ax.legend(frameon=False);save(fig,'fig4_class_agreement')
print(res[(res.configuration=='Primary')&res.test.isin(['Historical','Recent'])][['test','scenario','method','MAE','RMSE','class_agreement','underclassification','severe_missed']].to_string(index=False));print(meta)
