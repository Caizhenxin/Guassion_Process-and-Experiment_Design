from pathlib import Path
import numpy as np,pandas as pd,hashlib,sys,warnings
from scipy.stats import ttest_1samp
from statsmodels.stats.multitest import multipletests
from threadpoolctl import threadpool_limits
threadpool_limits(1)
out=Path(__file__).resolve().parent
root=out.parents[1]/'2_Data/Real_Data/New_Design'
files=sorted(root.glob('Condition*/*.csv'))
x=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
x['u']=x.groupby(['groupID','subjectID']).ngroup()
x=x.sort_values(['u','trialID']).reset_index(drop=True)
assert x.groupby('u').P.nunique().eq(1).all() and x.trialID.eq(x.groupby('u').cumcount()+1).all()
x['S']=x.Label.eq('self').astype(int)
x['M']=x.CorrectKey.eq(np.array(list('fjjf'))[(x.subjectID-1)%4]).astype(int)
assert x.M.eq((x.Shape==np.where(x.subjectID%2==0,'square','circle'))==x.S).all()
assert x.Response.notna().equals(x.RT.notna()) and x.Response.eq(x.CorrectKey).equals(x.Correct.eq(1))
assert x.timeout.eq(x.RT.isna()).all()
x['early']=x.RT.lt(.2);x['timing']=(x.stimulus_dur_actual-x['T']).abs().gt(.0167)
x['keep']=~(x.early|x.timing)
x['feedback']=np.select([x.RT.isna(),x.RT.lt(.15),x.Correct.eq(1)],['slow','fast','ok'],'error')
x['success']=100.*x.feedback.eq('ok')
x['omit']=100.*x.RT.isna()
x['acc']=100.*x.Correct.where(x.keep & x.RT.notna())
x['rt']=1000*x.RT.where(x.keep)
x['crt']=x.rt.where(x.Correct.eq(1))
x['respond']=100*(x.Response.eq(x.CorrectKey)==x.M).astype(float).where(x.rt.notna())
x['rightall']=100.*x.Correct.eq(1).astype(float).where(x.keep)
x['bin4']=(x.trialID-1)//4
a=x[x.stage=='practice'].copy()
f=x[x.stage=='formal'].copy()
assert len(a)==2168 and a.u.nunique()==41 and len(f)==31680 and f.u.nunique()==55
assert a.groupby('u').size().eq(a.groupby('u').P.first()).all()
assert a.groupby(['u','bin4','S','M']).size().eq(1).all() and f.groupby('u').size().eq(576).all()
assert (a.trialID<=a.P).all() and (f.trialID>f.P).all()
assert a['T'].between(.083,.084).all() and a.W.between(1.199,1.201).all()
def save(frame,name):frame.to_csv(out/(name+'.csv'),index=False,encoding='utf-8-sig',float_format='%.8f')
audit=[]
for stage,y in x.groupby('stage'):
 for p,d in y.groupby('P'):
  audit.append(dict(stage=stage,P=p,n=d.u.nunique(),trials=len(d),early=d.early.sum(),timing=d.timing.sum(),both=(d.early&d.timing).sum(),clean=d.keep.sum(),responses=d.rt.count(),errors=d.acc.eq(0).sum(),missing=d.RT.isna().sum(),**(d.feedback.value_counts().to_dict() if stage=='practice' else {})))
save(pd.DataFrame(audit),'audit')
print('SHA256',hashlib.sha256(b''.join(k.read_bytes() for k in files)).hexdigest())
print(pd.DataFrame(audit).to_string(index=False))
groups=a.groupby('u').P.first()
metrics=['success','omit','acc','rt','crt','respond','rightall']
def cells(d):
 c=d.groupby(['u','M','S']).agg({k:('median' if k in ['rt','crt'] else 'mean') for k in metrics}).unstack(['M','S'])
 return c
def spe(c,k,m):
 if m==2:return spe(c,k,1)-spe(c,k,0)
 return (c[k,m,1]-c[k,m,0])*(-1 if k in ['rt','crt','omit'] else 1)
rng=np.random.default_rng(20261228)
def stat(v):
 v=np.asarray(v.dropna(),float);n=len(v)
 if not n:return [0,*[np.nan]*5]
 if n==1:return [1,v[0],*[np.nan]*4]
 r=v[rng.integers(0,n,(5000,n))].mean(1)
 p=ttest_1samp(v,0).pvalue if v.std()>1e-9 else np.nan
 return [n,v.mean(),v.std(ddof=1),*np.quantile(r,[.025,.975]),p]
stats='n estimate sd lo hi p_t'.split()
curves=[];changes=[];raw=[]
def curve(name,d,step):
 series=[]
 for j,b in d.groupby((d.trialID-1)//step):
  c=cells(b);series.append(c)
  for k in metrics:
   for m in [0,1,2]:
    v=spe(c,k,m)
    val=[c[k,m,s].loc[v.notna()].mean() for s in [0,1]] if m!=2 else [np.nan]*2
    curves.append([name,j*step+1,(j+1)*step,k,m,*val,*stat(v)])
  for (m,s),r in b.groupby(['M','S']):
   raw.append([name,j*step+1,(j+1)*step,m,s,len(r),r.u.nunique(),r.rt.count(),r.success.mean(),r.omit.mean(),r.acc.mean(),r.rt.median(),r.crt.median()])
 if len(series)<2:return
 for k in metrics:
  for m in [0,1,2]:
   v=spe(series[0],k,m);w=spe(series[-1],k,m);ok=v.notna()&w.notna()
   changes.append([name,k,m,v[ok].mean(),w[ok].mean(),*stat(w-v)])
for name,d,step in [('all8',a[a.trialID<=8],4),('P8',a[a.P==8],4),('P32',a[a.P==32],16),('P120',a[a.P==120],40),('common32',a[(a.P>=32)&(a.trialID<=32)],16),('short_curve',a[(a.P>=32)&(a.trialID<=32)],8),('long_curve',a[a.P==120],20),('P120_early',a[(a.P==120)&(a.trialID<=32)],16),('P120_half',a[a.P==120],60)]:
 curve(name,d,step)
save(pd.DataFrame(curves,columns=['window','start','end','metric','M','stranger','self']+stats),'curves')
save(pd.DataFrame(raw,columns='window start end M S trials subjects responses success omit acc medianRT correctRT'.split()),'pooled')
delta=pd.DataFrame(changes,columns=['window','metric','M','first','last']+stats)
core=delta.window.isin(['common32','P120'])&delta.metric.isin(['rt','acc','success','omit'])
delta.loc[core,'holm24']=multipletests(delta.loc[core,'p_t'].fillna(1),method='holm')[1]
save(delta,'change')
print(delta[core].round(2).to_string(index=False))
# Feedback transitions to next encounter of identical shape-label combination
a['prev']=a.groupby(['u','M','S']).feedback.shift()
a['lag']=a.trialID-a.groupby(['u','M','S']).trialID.shift()
assert a.lag.dropna().between(1,7).all()
rows=[];paired=[]
for p,d in [('all',a),('P32',a[a.P==32]),('P120',a[a.P==120])]:
 for m in [-1,0,1]:
  b=d if m==-1 else d[d.M==m]
  for h,r in b.groupby('prev'):
   rows.append([p,m,h,r.u.nunique(),len(r),r.success.mean(),r.omit.mean(),r.acc.mean(),r.rt.median(),r.lag.mean()])
  for method in ['within_pair','within_pair_phase']:
   q=b.assign(phase=((b.trialID-1)*3//b.P if method.endswith('phase') else 0))
   for k in ['success','omit','acc','rt']:
    table=q.groupby(['u','M','S','phase','prev'])[k].mean().unstack('prev')
    for h in ['error','slow']:
     if h not in table:continue
     v=(table[h]-table.ok).groupby(level=0).mean()
     paired.append([p,m,method,k,h,*stat(v)])
save(pd.DataFrame(rows,columns='sample M previous n transitions next_success next_omit next_acc next_medianRT mean_lag'.split()),'feedback')
save(pd.DataFrame(paired,columns=['sample','M','adjust','metric','vs_ok']+stats),'feedback_paired')
# Individual consistency between alternating occurrences and formal blocks
parts=[]
for stage,d,split in [('practice',a,a.bin4%2),('formal',f,f.groupby(['u','block','S','M']).cumcount()%2)]:
 left,right=[cells(d[split==j]) for j in [0,1]]
 for p in [0,8,32,120,-1]:
  ids=d.loc[d.P.eq(p) if p>=0 else d.P.gt(0),'u'].unique()
  if not len(ids):continue
  for k in ['rt','acc','success','omit']:
   if stage=='formal' and k=='success':continue
   for m in [0,1,2]:
    pair=pd.concat([spe(r,k,m) for r in [left,right]],axis=1).loc[ids].dropna()
    if len(pair)>=4:parts.append([stage,p,k,m,len(pair),pair.corr().iloc[0,1]])
save(pd.DataFrame(parts,columns='stage P metric M n odd_even_r'.split()),'consistency')


