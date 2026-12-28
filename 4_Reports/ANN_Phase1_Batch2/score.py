from data2 import *
from scipy.stats import spearmanr
from threadpoolctl import threadpool_limits
threadpool_limits(1)
models=['Mean','Linear','GP','ANN']
B=1000
results=[];cellrows=[];folds=[];ci=[];seeds=[]
def quant(q,h=.5):
 cdf=q.cumsum(-1)
 target=h*cdf[...,-1]
 j=(cdf<target[...,None]).sum(-1).clip(0,31)
 r=np.take_along_axis(q,j[...,None],-1)[...,0]
 hi=np.take_along_axis(cdf,j[...,None],-1)[...,0]
 return 200+50*(j+1-(hi-target)/np.maximum(r,1e-15))
def derive(q):
 o=q[...,0]/q.sum(-1)
 rt=q[...,1:33]+q[...,33:]
 a=q[...,33:].sum(-1)/np.maximum(rt.sum(-1),1e-12)
 return 100*o,100*a,quant(rt),rt
def diff(x):return x[...,::2]-x[...,1::2]
def rm(x):return np.sqrt(np.nanmean(x**2,axis=-1))
def evaluate(n):
 counts,g,_,x=load(n)
 store=np.load(f'pred{n}.npz')
 rng=np.random.default_rng(20261228)
 weights=np.zeros((B+1,n));weights[0]=1
 for v in np.unique(g):
  idx=np.where(g==v)[0]
  weights[1:,idx]=rng.multinomial(len(idx),np.ones(len(idx))/len(idx),size=B)
 # Bootstrap the observed pooled median from exact RT, not bin midpoints.
 med=np.empty((B+1,192))
 obs=x[x.resp].sort_values('ms')
 raw=obs.groupby('cell').ms.quantile([.1,.25,.5,.75,.9]).unstack().values
 for k,d in obs.groupby('cell'):
  r=d.ms.to_numpy()
  cum=weights[:,d.id.to_numpy()].cumsum(1)
  size=cum[:,-1]
  lo=(cum<((size+1)//2)[:,None]).sum(1)
  hi=(cum<(size//2+1)[:,None]).sum(1)
  med[:,k]=np.where(size>0,(r[lo]+r[hi])/2,np.nan)
 assert np.allclose(med[0],raw[:,2])
 z=weights@counts.sum(2);hit=weights@counts[:,:,33:].sum(2)
 resp=weights@counts[:,:,1:].sum(2)
 acc=100*hit/np.where(resp>0,resp,np.nan)
 omit=100*(1-resp/z)
 da=-diff(acc);dr=diff(med)
 tests=list(splits(g))
 for task in ['design','P','T','W','person']:
  section=[(f,j,test) for f,(name,j,test) in enumerate(tests) if name==task]
  assert np.all(np.stack([s[2] for s in section]).sum(0)==1)
  scores={}
  for model in store.files:
   main=model in models
   pred=store[model].astype(float)
   total=np.zeros((n,192,65));nll=np.zeros(n);bl=np.zeros(4)
   for f,j,test in section:
    q=pred[f];a=counts*test[:,:,None];y=a.sum(0);num=y.sum(1)
    total+=num_for_person(a,q)
    loss=-(a*np.log(q.clip(1e-15))).sum((1,2));nll+=loss
    po=q[:,0];pa=q[:,33:].sum(1)/(1-po)
    miss=y[:,0];ok=y[:,33:].sum(1);err=y[:,1:33].sum(1)
    bl+=np.array([miss@(1-po)**2+(ok+err)@po**2,
      -miss@np.log(po)-(ok+err)@np.log1p(-po),
      -ok@np.log(pa)-err@np.log1p(-pa),ok@(1-pa)**2+err@pa**2])
    if main:
     ind=num>0
     assert np.array_equal(ind[::2],ind[1::2])
     yo,ya,yr,_=derive(y[ind]);qo,qa,qr,_=derive(q[ind])
     yr0=obs[test[obs.id,obs.cell]].groupby('cell').ms.median().reindex(np.where(ind)[0]).values
     ya[(y[ind,1:].sum(1)==0)]=np.nan
     folds.append([n,task,j,model,int(num.sum()),loss.sum()/num.sum(),rm(qo-yo),rm(qa-ya),rm(qr-yr0),rm(diff(qr-yr0)),rm(diff(qa-ya))])
   b=B+1 if main else 1
   # recombine out-of-fold predictions, weighted by retained trial counts
   point=total.sum(0)
   po,pa,pr,rt=derive(point)
   if main:
    rates=total[:,:,0];correct=total[:,:,33:].sum(2)
    o=100*(weights@rates)/z
    aa=100*(weights@correct)/(z-weights@rates)
    # only person folds vary in predictions within a design cell
    if task=='person':
     hist=total[:,:,1:33]+total[:,:,33:]
     rr=np.vstack([quant((u@hist.reshape(n,-1)).reshape(len(u),192,32)) for u in np.array_split(weights,25)])
    else:rr=np.broadcast_to(pr,(b,192))
   else:o,aa,rr=po[None],pa[None],pr[None]
   er=diff(rr)-dr[:b];ea=-diff(aa)-da[:b]
   vals=dict(NLL=(weights[:b]@nll)/z[:b].sum(1),Omit=rm(o-omit[:b]),ACC=rm(aa-acc[:b]),RT=rm(rr-med[:b]),dRT=rm(er),dACC=rm(ea))
   row=dict(n=n,task=task,model=model,**{k:v[0] for k,v in vals.items()})
   if not main:seeds.append(row);continue
   scores[model]=vals
   truehist=counts.sum(0)[:,1:33]+counts.sum(0)[:,33:]
   row['W1_ms']=50*np.abs((truehist/truehist.sum(1,keepdims=True)-rt/rt.sum(1,keepdims=True)).cumsum(1)).sum(1).mean()
   row.update(omitBrier=bl[0]/len(x),omitLog=bl[1]/len(x),accLog=bl[2]/len(obs),accBrier=bl[3]/len(obs),
    qMAE=np.mean(np.abs(np.stack([quant(rt,h) for h in [.1,.25,.5,.75,.9]],1)-raw)),
    RT_MAE=np.abs(pr-med[0]).mean(),ACC_MAE=np.abs(pa-acc[0]).mean(),
    dRT_MAE=np.abs(er[0]).mean(),dACC_MAE=np.abs(ea[0]).mean(),
    matchRT=rm(er[0,1::2]),nonRT=rm(er[0,::2]),matchACC=rm(ea[0,1::2]),nonACC=rm(ea[0,::2]),
    signRT=np.mean(np.sign(diff(pr))==np.sign(dr[0])),signACC=np.mean(np.sign(-diff(pa))==np.sign(da[0])))
   for label,y,h in [('RT',dr[0],diff(pr)),('ACC',da[0],-diff(pa))]:
    for mm in [0,1]:
     v=h[mm::2];row['rho'+label+str(mm)]=spearmanr(y[mm::2],v).statistic if np.ptp(v)>1e-7 else np.nan
   results.append(row)
   for j,k in enumerate(range(0,192,2)):
    cellrows.append([n,task,model,*grid[k,:4],dr[0,j],diff(pr)[j],da[0,j],-diff(pa)[j],*med[0,k:k+2],*pr[k:k+2],*acc[0,k:k+2],*pa[k:k+2],*omit[0,k:k+2],*po[k:k+2]])
  for key in scores['ANN']:
   for model in models:
    for typ,v in [('absolute',scores[model][key]),('ANN-minus',scores['ANN'][key]-scores[model][key])]:
     ci.append([n,task,key,typ,model,v[0],*np.nanpercentile(v[1:],[2.5,97.5])])
  print(n,task,flush=True)
def num_for_person(a,q):return a.sum(2)[:,:,None]*q
for n in [55,29]:evaluate(n)
for name,data,cols in [
 ('metrics',results,None),('seed_scores',seeds,None),
 ('intervals',ci,'n task metric type model estimate low high'),
 ('folds',folds,'n task holdout model trials NLL Omit ACC RT dRT dACC'),
 ('cells',cellrows,'n task model P T W match true_dRT pred_dRT true_dACC pred_dACC '+' '.join(a+'_'+b+'_'+c for a in ['RT','ACC','omit'] for b in ['true','pred'] for c in ['stranger','self']))]:
 pd.DataFrame(data,columns=cols.split() if cols else None).to_csv(name+'.csv',index=False)

