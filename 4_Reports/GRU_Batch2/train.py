"""CPU, offline. Only practice histories enter the context encoder."""
from pathlib import Path
import torch as t, numpy as np,pandas as pd,itertools,time
from torch import nn
from sklearn.model_selection import StratifiedKFold
t.set_num_threads(1)
base=Path(__file__).resolve().parent
files=sorted((base.parents[1]/'2_Data/Real_Data/New_Design').glob('Condition*/*.csv'))
x=pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
x['u']=x.groupby(['groupID','subjectID']).ngroup()
x=x.sort_values(['u','trialID']).reset_index(drop=True)
assert x.trialID.eq(x.groupby('u').cumcount()+1).all()
x['s']=x.Label.eq('self').astype(int)
# Encode the physical shape in terms of the rule seen during initial instruction.
x['g']=(x.Shape==np.where(x.subjectID%2==0,'square','circle')).astype(int)
x['m']=x.s.eq(x.g)
key=np.array(list('fjjf'))[(x.subjectID-1)%4]
assert x.m.eq(x.CorrectKey.eq(key)).all()
x['choice']=x.Response.eq(key).astype(int)
x['o']=x.RT.isna()
assert x.o.eq(x.Response.isna()).all() and x.choice.eq(x.m).where(~x.o,False).eq(x.Correct.eq(1)).all()
x['keep']=~(x.RT.lt(.2)|(x.stimulus_dur_actual-x['T']).abs().gt(.0167))
x['pr']=x.stage.eq('practice')
x['ms']=x.RT*1000
x['y']=np.where(x.o,0,1+32*x.choice+np.floor((x.ms.fillna(200)-200)/50)).astype(int)
a=x[x.pr].copy();f=x[~x.pr].copy()
P=x.groupby('u').P.first().to_numpy()
assert len(P)==55 and len(a)==2168 and len(f)==31680 and f.keep.sum()==31140 and a.keep.sum()==2135
assert a.trialID.le(a.P).all() and f.trialID.gt(f.P).all()
grid=np.array(list(itertools.product([33,83,150,250],[800,1200,1800],[0,1],[0,1])))
keys=dict(zip(map(tuple,grid),range(48)))
f['cell']=[keys[k] for k in zip((1000*f['T']).round(),(100*f.W).round()*10,f.s,f.g)]
assert f.groupby(['u','cell']).size().eq(12).all()
X=np.zeros((55,168,7),np.float32);H=np.zeros((55,120,9),np.float32);Y=np.zeros((55,168,65),np.float32)
idx=a.u.values,a.trialID.values-1
X[idx]=np.stack([2*a.s-1,2*a.g-1,(83-140)/110+0*a.s,-.2+0*a.s,np.log1p(a.P)/4.8,np.log(a.trialID)/4.8,np.ones(len(a))],1)
fb=np.select([a.o,a.RT<.15,a.Correct.eq(1)],[0,1,2],3)
H[idx]=np.column_stack([2*a.s-1,2*a.g-1,np.where(a.o,0,2*a.choice-1),a.RT.fillna(0),a.o,np.eye(4)[fb]])
for u,p in enumerate(P):
 T,W,S,G=grid.T
 X[u,120:]=np.stack([2*S-1,2*G-1,(T-140)/110,(W-1300)/500,np.full(48,np.log1p(p)/4.8),np.full(48,np.log1p(p)/4.8),np.zeros(48)],1)
for q,j in [(a,a.trialID-1),(f,120+f.cell)]:
 r=q.keep
 np.add.at(Y,(q.u[r],j[r],q.y[r]),1)
window=np.r_[np.full(120,1200),grid[:,1]]
valid=np.c_[np.ones(168,bool),np.tile(200+50*np.arange(32)<window[:,None],2)]
assert not Y[:,~valid].any() and Y.sum()==33275
X,H,Y=t.tensor(X),t.tensor(H),t.tensor(Y)
mask=t.where(t.tensor(valid),0.,-1e5)
class Net(nn.Module):
 def __init__(self,kind):
  super().__init__();self.kind=kind
  if kind=='GRU':self.encoder=nn.GRU(9,12,batch_first=True)
  if kind=='Pool':self.encoder=nn.Sequential(nn.Linear(9,20),nn.SiLU(),nn.Linear(20,12))
  self.head=nn.Sequential(nn.Linear(7 if kind=='MLP' else 19,32),nn.SiLU(),nn.Linear(32,32),nn.SiLU(),nn.Linear(32,65))
 def forward(self,ids,h):
  features=X[ids]
  if self.kind!='MLP':
   if self.kind=='GRU':z,_=self.encoder(h)
   else:z=self.encoder(h).cumsum(1)/t.arange(1,121)[None,:,None]
   # Before trial t, only events through t-1 are available.
   z=t.cat([t.zeros(len(ids),1,12),z],1)
   last=z[t.arange(len(ids)),t.tensor(P[ids],dtype=t.long)]
   context=t.cat([z[:,:120],last[:,None,:].expand(-1,48,-1)],1)
   features=t.cat([features,context],2)
  return (self.head(features)+mask).log_softmax(2)
seeds=[17,41,73]
if __name__=='__main__':
 start=time.time();print(t.__version__,flush=True)
 res={k:np.zeros((len(seeds),*Y.shape),np.float32) for k in ['MLP','Pool','GRU','shuffle']}
 folds=np.full(55,-1)
 for fold,(tr,te) in enumerate(StratifiedKFold(5,shuffle=True,random_state=20270102).split(P,P)):
  assert not set(tr)&set(te);folds[te]=fold
  for kind in ['MLP','Pool','GRU']:
   for i,seed in enumerate(seeds):
    t.manual_seed(seed);net=Net(kind)
    opt=t.optim.AdamW(net.parameters(),lr=.012,weight_decay=.02)
    for step in range(100):
     lp=net(tr,H[tr])
     losses=[-(lp[:,sl]*Y[tr,sl]).sum()/Y[tr,sl].sum() for sl in [slice(0,120),slice(120,None)]]
     loss=sum(losses)/2
     opt.zero_grad();loss.backward();nn.utils.clip_grad_norm_(net.parameters(),2.);opt.step()
    with t.no_grad():
     q=net(te,H[te]).exp()
     assert t.isfinite(q).all() and t.allclose(q.sum(-1),t.ones_like(q[:,:,0]),atol=1e-5)
     res[kind][i,te]=q.numpy()
     if kind=='GRU':
      rng=np.random.default_rng(771+fold);r=[]
      for j in range(20):
       h=H[te].clone()
       for b,u in enumerate(te):h[b,:P[u]]=h[b,rng.permutation(P[u])]
       # Only formal predictions are scored with permuted practice events.
       r.append(net(te,h)[:,120:].exp())
      res['shuffle'][i,te,120:]=t.stack(r).mean(0).numpy()
      h=H[te].clone();h[:,3:]=0
      assert t.allclose(q[:,:4],net(te,h).exp()[:,:4],atol=1e-6)
   print(fold,kind,sum(m.numel() for m in net.parameters()),round(time.time()-start,1),flush=True)
 assert (folds>=0).all()
 np.savez_compressed(base/'local_oof.npz',folds=folds,**res)
 print('done',time.time()-start,flush=True)

