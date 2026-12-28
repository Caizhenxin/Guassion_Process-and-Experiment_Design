import torch as th,time,platform,sklearn,scipy
from data2 import *
th.set_num_threads(5)
th.set_num_interop_threads(1)
F=th.float32
X=th.tensor(np.stack([np.log1p(p)/2.4-1,(t-140)/110,(w-1300)/500,2*m-1,2*i-1],1),dtype=F)
valid=th.tensor(np.c_[np.ones(192,bool),np.tile(200+50*np.arange(32)<w[:,None],2)])
mask=th.where(valid,0.,-1e5)
K=th.exp(-.5*th.cdist(X,X).square()/1.4**2)+.5
L=th.linalg.cholesky(K+1e-5*th.eye(192))
Z=th.cat([X,th.ones(192,1)],1)
seeds=[17,41,73,101,137]
def simple(y):
 # Smoothed empirical rates by label and match. Renormalize timing within response window.
 a=y.reshape(-1,48,4,65).sum(1).repeat(1,48,1)+.5
 o=a[:,:,:1]/a.sum(2,keepdim=True)
 q=a[:,:,1:]*valid[:,1:]
 return th.cat([o,(1-o)*q/q.sum(2,keepdim=True)],2)
def kernel(y,gp):
 z=L if gp else Z
 u=th.zeros((len(y),z.shape[1],65),requires_grad=True)
 opt=th.optim.Adam([u],lr=.07)
 for j in range(300):
  pred=z@u+mask
  loss=-(pred.log_softmax(2)*y).sum()+.5*u.square().sum()
  opt.zero_grad();loss.backward();opt.step()
  if j==219:opt.param_groups[0]['lr']=.015
 return (z@u.detach()+mask).softmax(2)
def net(y,val,seed,stop=None):
 th.manual_seed(seed)
 def weight(a,b):return (th.randn(1,a,b)*(1/a)**.5).repeat(len(y),1,1).requires_grad_()
 def bias(b):return th.zeros(len(y),1,b,requires_grad=True)
 A,B,C,D,E,H=params=[weight(5,16),bias(16),weight(16,16),bias(16),weight(16,65),bias(65)]
 opt=th.optim.AdamW(params,lr=.018,weight_decay=.015)
 def forward():
  h=th.nn.functional.silu(X@A+B)
  return th.nn.functional.silu(h@C+D)@E+H+mask
 best=th.full((len(y),),th.inf)
 epochs=th.zeros(len(y),dtype=th.int64)
 out=th.zeros_like(y)
 for step in range(1,301 if stop is None else int(stop.max())+1):
  lp=forward().log_softmax(2)
  loss=(-(lp*y).sum((1,2))/y.sum((1,2))).sum()
  opt.zero_grad();loss.backward();opt.step()
  if step%5==0:
   with th.no_grad():
    lp=forward().log_softmax(2)
    if stop is None:
     nll=-(lp*val).sum((1,2))
     epochs[nll<best]=step;best=th.minimum(best,nll)
    else:out[stop==step]=lp[stop==step].exp()
 return epochs if stop is None else out
def fit(n):
 c,g,_,_=load(n)
 tr=[];va=[];names=[]
 for name,j,test in splits(g):
  train=~test
  rng=np.random.default_rng(20261228)
  ids=[rng.choice(np.where((g==v)&train.any(1))[0]) for v in np.unique(g[train.any(1)])]
  inside=train & np.isin(np.arange(n),ids)[:,None]
  assert not (inside&test).any()
  tr.append(np.einsum('sc,scy->cy',train,c))
  va.append(np.einsum('sc,scy->cy',inside,c))
  names.append(name+'_'+j)
 y=th.tensor(np.stack(tr));v=th.tensor(np.stack(va))
 assert (v.sum((1,2))>0).all() and (y*(~valid)).sum()==0
 res={'Mean':simple(y),'Linear':kernel(y,False),'GP':kernel(y,True)}
 print(n,'baselines',time.time()-start,flush=True)
 es={}
 for seed in seeds:
  stop=net(y-v,v,seed)
  es[seed]=stop.numpy()
  res['ANN'+str(seed)]=net(y,None,seed,stop)
  print(n,seed,stop.float().mean().item(),time.time()-start,flush=True)
 res['ANN']=th.stack([res['ANN'+str(s)] for s in seeds]).mean(0)
 pd.DataFrame(es,index=names).to_csv(f'epochs{n}.csv')
 for q in res.values():
  assert th.allclose(q.sum(2),th.ones_like(q[:,:,0]),atol=1e-5) and (q*(~valid)).sum()==0
 np.savez_compressed(f'pred{n}.npz',**{k:q.numpy() for k,q in res.items()})
if __name__=='__main__':
 start=time.time()
 print(platform.python_version(),np.__version__,pd.__version__,th.__version__,scipy.__version__,sklearn.__version__,flush=True)
 for n in [55,29]:fit(n)
