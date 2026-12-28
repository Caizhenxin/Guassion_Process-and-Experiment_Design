import pandas as pd,numpy as np,sys,itertools
from pathlib import Path
p=Path(__file__).resolve().parent/(sys.argv[1] if len(sys.argv)>1 else 'run01')
q=pd.read_csv(p/'ppc.csv')
print(q[q.metric.isin(['all_om','delta_rt_ms','delta_acc_pp','all_acc'])].round(3).to_string(index=False))
c=pd.read_csv(p/'core.csv')
d=pd.read_csv(p/'diagnostics.csv')
print('diag',d.rhat.max(),d.bulk.min(),d['tail'].min())
print(c.pivot(index='g',columns='param',values='mean').round(3))
r=np.random.default_rng(151)
v={}
for g in range(3,9):
    with np.load(p/f'g{g}/g{g}_refit_chains.npz') as a:
        v[g]=r.permutation((a['v(1)']-a['v(0)']).ravel())
out=[]
for i,j in itertools.combinations(v,2):
    x=v[i]-v[j];l,h=np.quantile(x,[.025,.975])
    out.append(dict(i=i,j=j,mean=x.mean(),lo=l,hi=h,p_gt_zero=(x>0).mean()))
df=pd.DataFrame(out)
print(df.round(3).to_string(index=False))
df.to_csv(p/'pairs.csv',index=False)
print('metrics',q[~q.metric.str.startswith('delta')].groupby(q.metric.str.split('_',n=1).str[1]).inside.sum())

