import sys,zipfile,pathlib
import numpy as np,pandas as pd
from scipy.special import xlogy
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
P=pathlib.Path(sys.argv[2]);P.mkdir(parents=True,exist_ok=True)
cols=['BSK5','Hlorid','Sulfat','Amoniy','Nitrit','Nitrat','HSK','Fosfat']; ref=np.array([3,100,120,.30*18.039/14.007,.010*46.005/14.007,.50*62.004/14.007,30,.050*94.971/30.974]); alt=ref.copy();alt[4]*=2
with zipfile.ZipFile(sys.argv[1]) as z:d=pd.read_csv(z.open('observations.csv'),low_memory=False)
b=d[d.Riverbas_Name.eq('Дон')].copy();b['year']=pd.to_datetime(b.Controle_Date).dt.year;b['complete']=b[cols].notna().all(1);recent=b[b.year>=2022];masks=recent.loc[recent[cols].notna().sum(1).between(1,7),cols].notna().to_numpy();assert masks[:,0].all()
periods=[('Train',2006,2014),('Historical',2015,2018),('Transition',2019,2021),('Recent',2022,2026)];sets={k:b[b.complete & b.year.between(l,h)] for k,l,h in periods};tr=sets['Train'][cols].to_numpy(float);lo=tr.min(0);hi=tr.max(0);z=(tr-lo)/(hi-lo);p=z/z.sum(0);w=1+xlogy(p,p).sum(0)/np.log(len(tr));w[0]=0;w/=w.sum();med=np.median(tr,axis=0);equal=np.r_[0,np.repeat(1/7,7)]
stats=[];bands=[];urban=[];perf=[];thresholds=[];site=[];sensitivity=[];importance=[]
for name,s in sets.items():
 a=s[cols].to_numpy(float);q=a/ref@w;trq=tr/ref@w
 for c,x,l,h in zip(cols+['EWQI7'],list(a.T)+[q],list(lo)+[trq.min()],list(hi)+[trq.max()]):
  stats.append(dict(period=name,parameter=c,n=len(a),median=np.median(x),q25=np.quantile(x,.25),q75=np.quantile(x,.75),min=x.min(),max=x.max(),outside_train=((x<l)|(x>h)).mean()))
 pd.DataFrame(a,columns=cols).corr(method='spearman').to_csv(P/f'correlation_{name}.csv')
 for j,count in enumerate(np.bincount(np.searchsorted([.3,1,1.5,2,4,8],q,side='left'),minlength=7)):bands.append(dict(period=name,band=j+1,count=count))
for name,pat in [('Udy',r'(?i)\bУд[аиі]\b'),('Lopan',r'(?i)Лопан'),('Kharkiv river',r'(?i)р\.\s*Харків|річка\s+Харків')]:
 u=b[b.Post_Name.str.contains(pat,na=False,regex=True)]
 for period,l,h in periods:
  s=u[u.year.between(l,h)];urban.append(dict(name=name,period=period,events=len(s),complete=int(s.complete.sum()),posts=s.Post_ID.nunique()))
 u[['Post_ID','Post_Name']].drop_duplicates().to_csv(P/f'urban_{name.replace(" ","_")}_names.csv',index=False)
# Explicit city-labelled river entries and upstream Udy entry, not a verified municipal boundary.
city=b[b.Post_Name.str.contains(r'(?i)^р\.\s*(Харків|Лопань|Уди),.*м\.\s*Харков|^р\.\s*(Харків|Лопань|Уди),.*м\.\s*Харків',regex=True,na=False)].copy()
city[['Post_ID','Post_Name']].drop_duplicates().to_csv(P/'urban_city_named_posts.csv',index=False)
for period,l,h in periods:
 s=city[city.year.between(l,h)];urban.append(dict(name='Explicit Kharkiv-city/upstream names',period=period,events=len(s),complete=int(s.complete.sum()),posts=s.Post_ID.nunique()))
for name,rows in [('distributions',stats),('band_counts',bands),('urban_name_screen',urban)]:pd.DataFrame(rows).to_csv(P/(name+'.csv'),index=False)
rng=np.random.default_rng(20261206);em=masks[rng.integers(len(masks),size=len(tr))];rm=rng.random(tr.shape)>.25
random2=np.random.default_rng(20261207).random(tr.shape)>.25
configs={'RF-A':np.ones_like(tr,bool),'RF-B':np.concatenate([np.ones_like(tr,bool),random2,rm]),'RF-C':np.concatenate([np.ones_like(tr,bool),em,rm]),'Ridge':np.concatenate([np.ones_like(tr,bool),em,rm])};models={}
for name,mm in configs.items():
 v=np.tile(tr,(len(mm)//len(tr),1));models[name]=[]
 for j in range(1,8):
  sel=np.arange(8)!=j;X=np.column_stack([np.where(mm[:,sel],v[:,sel],med[sel]),mm[:,sel]]);model=make_pipeline(StandardScaler(),Ridge(alpha=1.0)) if name=='Ridge' else RandomForestRegressor(n_estimators=40,min_samples_leaf=5,max_features=.8,n_jobs=4,random_state=42+j);model.fit(X,v[:,j]);models[name].append(model)
 print('fit',name,flush=True)
for tn,s in sets.items():
 if tn=='Train':continue
 te=s[cols].to_numpy(float);n=len(te);reps=30;
 # Descriptive permutation sensitivity of RF-C concentration predictions when all other predictors are observed.
 if tn in ['Historical','Recent']:
  rpi=np.random.default_rng(9876)
  for j,model in enumerate(models['RF-C'],1):
   sel=np.arange(8)!=j; names=np.array(cols)[sel]; X=np.column_stack([te[:,sel],np.ones((n,7))]); baseline=np.abs(model.predict(X)-te[:,j]).mean()
   for k,c in enumerate(names):
    errors=[]
    for _ in range(5):
     Xp=X.copy();Xp[:,k]=rpi.permutation(Xp[:,k]);errors.append(np.abs(model.predict(Xp)-te[:,j]).mean()-baseline)
    importance.append(dict(period=tn,target=cols[j],predictor=c,baseline_MAE=baseline,permuted_MAE_increase=np.mean(errors)))
 rng=np.random.default_rng(12345);emp=masks[rng.integers(len(masks),size=(reps,n))];k=(~emp[:,:,1:]).sum(2);rnd=np.ones_like(emp);rnd[:,:,1:]=np.argsort(np.argsort(rng.random((reps,n,7)),axis=2),axis=2)>=k[:,:,None];assert np.array_equal((~emp).sum(2),(~rnd).sum(2)) and rnd[:,:,0].all()
 for sn,mm in [('Empirical',emp),('Matched random 7',rnd)]:
  mask=mm.reshape(-1,8);v=np.tile(te,(reps,1));truth=v/ref@w;iqr=np.quantile(truth,.75)-np.quantile(truth,.25);avail=mask@w;lb=np.where(mask,v/ref,0)@w;preds={'Renormalisation':lb/avail,'Median':np.where(mask,v,med)/ref@w,'Lower bound':lb};outs={'Median':np.where(mask,v,med)}
  for name,ms in models.items():
   out=np.where(mask,v,med)
   for j,model in enumerate(ms,1):
    ix=~mask[:,j];sel=np.arange(8)!=j
    if ix.any():
     X=np.column_stack([np.where(mask[ix][:,sel],v[ix][:,sel],med[sel]),mask[ix][:,sel]]);out[ix,j]=np.maximum(0,model.predict(X))
   outs[name]=out;preds[name]=out/ref@w
  for method,pred in preds.items():
   err=pred-truth;cl=np.searchsorted([.3,1,1.5,2,4,8],pred,side='left');tc=np.searchsorted([.3,1,1.5,2,4,8],truth,side='left');perf.append(dict(period=tn,scenario=sn,method=method,n=n,instances=len(pred),missing_scored=(~mask[:,1:]).mean(),MAE=np.abs(err).mean(),MAE_IQR=np.abs(err).mean()/iqr,RMSE=np.sqrt((err**2).mean()),bias=err.mean(),agreement=(cl==tc).mean(),under=(cl<tc).mean()))
   for t in [1,2,4]:
    a=truth>t;c=pred>t;tp=(a&c).sum();fp=(~a&c).sum();fn=(a&~c).sum();tnum=(~a&~c).sum();se=tp/(tp+fn) if tp+fn else np.nan;sp=tnum/(tnum+fp) if tnum+fp else np.nan;thresholds.append(dict(period=tn,scenario=sn,method=method,threshold=t,TP=tp,FP=fp,FN=fn,TN=tnum,sensitivity=se,specificity=sp,FPR=1-sp,balanced_accuracy=(se+sp)/2))
   if sn=='Empirical':
    for post,ae in pd.DataFrame({'Post_ID':np.tile(s.Post_ID.to_numpy(),reps),'ae':np.abs(err)}).groupby('Post_ID'):site.append(dict(period=tn,method=method,Post_ID=post,n=len(ae)//reps,MAE=ae.ae.mean()))
  if sn=='Empirical':
   for mode,ww,rr in [('Entropy',w,ref),('Equal',equal,ref),('Nitrite reference x2',w,alt)]:
    true=v/rr@ww;pp={'Renormalisation':np.where(mask,v/rr,0)@ww/(mask@ww)};pp.update({m:o/rr@ww for m,o in outs.items()})
    for m,pred in pp.items():sensitivity.append(dict(period=tn,configuration=mode,method=m,MAE=np.abs(pred-true).mean(),MAE_IQR=np.abs(pred-true).mean()/(np.quantile(true,.75)-np.quantile(true,.25))))
 print('evaluated',tn,flush=True)
for name,rows in [('performance',perf),('threshold_metrics',thresholds),('post_errors',site),('weight_reference_sensitivity',sensitivity),('permutation_sensitivity',importance)]:pd.DataFrame(rows).to_csv(P/(name+'.csv'),index=False)
