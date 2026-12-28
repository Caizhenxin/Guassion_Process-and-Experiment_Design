import numpy as np,pandas as pd,arviz as az,sys
from pathlib import Path
d=Path('/work')
rows=[]
for g in range(1,9):
 for method in ['censor','drop']:
    loc=d/f'{method}{g}'
    with np.load(loc/'fit_chains.npz') as t:
        a={k:t[k] for k in t.files if k not in ('deviance','lp')}
    a['SPE_v']=a['v(1)']-a['v(0)']
    for k,x in a.items():
        assert x.shape==(4,6000) and np.isfinite(x).all()
        distinct=len({r.tobytes() for r in x})
        lo,hi=np.quantile(x,[.025,.975])
        r=float(az.rhat(x,method='rank'));b=float(az.ess(x,method='bulk'));tail=float(az.ess(x,method='tail'))
        rows.append(dict(g=g,method=method,param={'v(1)':'v_self','v(0)':'v_stranger'}.get(k,k),mean=x.mean(),sd=x.std(),lo=lo,hi=hi,positive=(x>0).mean(),mcse=float(az.mcse(x,method='mean')),rhat=r,bulk=b,tail=tail,distinct=distinct,ok=(distinct==4 and r<=1.01 and min(b,tail)>=400)))
    print(g,method,flush=True)
df=pd.DataFrame(rows)
df.to_csv(d/'diagnostics.csv',index=False)
df[df.param.isin(['v_self','v_stranger','z','t','a','SPE_v'])].to_csv(d/'core.csv',index=False)
print(df.groupby(['method','g']).ok.agg(['sum','size']))

