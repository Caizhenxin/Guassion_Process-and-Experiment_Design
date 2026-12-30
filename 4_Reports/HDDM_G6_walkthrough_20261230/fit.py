import sys,time,random,hddm,pandas as pd,numpy as np,arviz as az
from pathlib import Path
mode=sys.argv[1]
i=int(sys.argv[2])
N,B=(60,20) if mode=='pilot' else (2200,700)
seed=13000+i+(100 if mode=='main' else 0)
random.seed(seed)
np.random.seed(seed)
print(sys.version,hddm.__version__,az.__version__,mode,i,N,B,seed)
d=pd.read_csv('input.csv')
# identity 只改变漂移率；其余参数在同一人内共享
m=hddm.HDDM(d,include=['v','a','t'],depends_on={'v':'identity'},bias=False,p_outlier=.05)
print(m.get_stochastics().index)
if mode=='pilot':
 for k in ['v(0)','a','t','v_std','a_std','t_std']:
  node=m.nodes_db.loc[k,'node']
  print(k,type(node),node.parents.value)
start=time.time()
m.sample(N,burn=B,progress_bar=False)
x=m.get_traces()
assert len(x)==N-B and np.isfinite(x.values).all()
x.to_csv(f'{mode}/chain{i}.csv',index=False)
print(x.shape,time.time()-start,x[['a','t','v(0)','v(1)']].mean())
