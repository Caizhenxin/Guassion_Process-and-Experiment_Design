from train import *
r=np.load(base/'local_oof.npz')
assert np.array_equal(np.sort(np.bincount(r['folds'])),[11]*5)
cnt=Y.numpy().astype(float)
def metrics(q):
 o=q[...,0]
 resp=q[...,1:33]+q[...,33:]
 pm=q[...,33:].sum(-1)
 return o,pm,resp
def median(hist):
 hi=hist.cumsum(-1);targ=hi[:,-1]*.5
 j=(hi<targ[:,None]).sum(1)
 return 200+50*(j+1-(hi[np.arange(55),j]-targ)/hist[np.arange(55),j])
def outcomes(q):
 output={}
 for m in [1,0]:
  cell=[]
  for s in [0,1]:
   idx=(grid[:,2]==s)&((grid[:,2]==grid[:,3])==m)
   # Balanced scheduled trials: uniform average over twelve time conditions
   o,pm,h=metrics(q[:,120:][:,idx].mean(1))
   acc=(pm if m else (1-o-pm))/(1-o)
   cell.append([median(h),100*acc,100*o])
  for j,k in enumerate(['RT','ACC','omit']):
   output[m,k]=(cell[0][j]-cell[1][j])*(-1 if k=='ACC' else 1)
 return output
obs={}
for m in [1,0]:
 z=f[f.keep & f.m.eq(m)]
 for k in ['RT','ACC','omit']:
  if k=='RT':h=z.groupby(['u','s']).ms.median()
  if k=='ACC':h=z.groupby(['u','s']).Correct.mean()*100
  if k=='omit':h=z.groupby(['u','s']).o.mean()*100
  mat=h.unstack().values
  assert mat.shape==(55,2) and np.isfinite(mat).all()
  obs[m,k]=(mat[:,0]-mat[:,1])*(-1 if k=='ACC' else 1)
data=[];rows=[];err={};nll={}
for kind in ['MLP','Pool','GRU','shuffle','base']:
 for i in ([-1] if kind=='base' else [-1,0,1,2]):
  label='ensemble' if i==-1 else str(seeds[i])
  if kind!='base':
   q=(r[kind].mean(0) if i==-1 else r[kind][i]).astype(float)
   for phase,sl in [('practice',slice(0,120)),('formal',slice(120,None))]:
    if phase=='practice' and kind=='shuffle':continue
    p=q[:,sl];y=cnt[:,sl];o,pm,h=metrics(p)
    po,pcm,_=metrics(y);num=y.sum(-1);answered=num-po
    loss=-(y*np.log(p.clip(1e-15))).sum((1,2))
    prob=pm/(1-o).clip(1e-12)
    omerr=po*(1-o)**2+answered*o**2
    choice=pcm*(1-prob)**2+(answered-pcm)*prob**2
    for scope,ids in [('practiced',P>0),('all55',P>=0),('long',P==120)]:
     if phase=='practice' and scope=='all55':continue
     n=num[ids].sum();nans=answered[ids].sum()
     data.append([kind,label,phase,scope,n,loss[ids].sum()/n,omerr[ids].sum()/n,choice[ids].sum()/nans,(loss[ids]/num[ids].sum(1)).mean()])
    if i==-1:nll[kind,phase]=loss[P>0]/num[P>0].sum(1)
   out=outcomes(q)
  else:
   out={key:np.array([v[r['folds']!=fold].mean() for fold in r['folds']]) for key,v in obs.items()}
  for (m,k),v in obs.items():
   pred=out[m,k]
   for scope,ids in [('practiced',P>0),('all55',P>=0),('long',P==120)]:
    e=pred[ids]-v[ids]
    rows.append([kind,label,scope,m,k,len(e),v[ids].mean(),pred[ids].mean(),np.sqrt((e**2).mean()),abs(e).mean()])
    if i==-1 and scope=='practiced':err[kind,m,k]=e
def save(a,n,cols):
 df=pd.DataFrame(a,columns=cols.split());df.to_csv(base/(n+'.csv'),index=False,encoding='utf-8-sig');return df
d=save(data,'behavior','model seed phase scope trials NLL omitBrier choiceBrier personNLL')
s=save(rows,'spe','model seed scope match metric n observed predicted RMSE MAE')
rng=np.random.default_rng(17);idx=rng.integers(0,41,(5000,41))
ci=[]
for ref in ['MLP','Pool','shuffle','base']:
 for m,k in obs:
  rm=lambda z:np.sqrt((z**2).mean(-1))
  v=err['GRU',m,k];w=err[ref,m,k]
  ci.append([ref,m,k,rm(v)-rm(w),*np.percentile(rm(v[idx])-rm(w[idx]),[2.5,97.5])])
 for phase in ['practice','formal']:
  if (ref,phase) in nll:
   delta=nll['GRU',phase]-nll[ref,phase]
   ci.append([ref,-1,phase,delta.mean(),*np.percentile(delta[idx].mean(1),[2.5,97.5])])
b=save(ci,'paired','reference match metric delta low high')
print(d.query("seed=='ensemble' and scope=='practiced'").round(5).to_string(index=False))
print(s.query("seed=='ensemble' and scope=='practiced' and metric!='omit'").round(3).to_string(index=False))
print(b.query("reference in ['MLP','Pool'] and metric!='omit'").round(4))
