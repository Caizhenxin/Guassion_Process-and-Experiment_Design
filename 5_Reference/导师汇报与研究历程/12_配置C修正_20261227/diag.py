import numpy as np,pandas as pd,arviz as az,sys
from pathlib import Path
p=Path('/analysis')
rows=[]
for g in range(3,9):
    with np.load(p/f'g{g}/g{g}_refit_chains.npz') as t:
        a={k:t[k] for k in t.files if k not in ('deviance','lp')}
        a['SPE_v']=a['v(1)']-a['v(0)']
        for k,x in a.items():
            assert x.shape==(4,6000) and np.isfinite(x).all()
            distinct=len({r.tobytes() for r in x})
            lo,hi=np.quantile(x,[.025,.975])
            r=float(az.rhat(x,method='rank'))
            b=float(az.ess(x,method='bulk')); tail=float(az.ess(x,method='tail'))
            rows.append(dict(g=g,param=k,mean=x.mean(),sd=x.std(),lo=lo,hi=hi,p_positive=(x>0).mean(),rhat=r,bulk=b,tail=tail,distinct=distinct,ok=(distinct==4 and r<=1.01 and min(b,tail)>=400)))
df=pd.DataFrame(rows)
df.to_csv(p/'diagnostics.csv',index=False)
df[df.param.isin(['v(1)','v(0)','z','t','a','SPE_v'])].to_csv(p/'core.csv',index=False)
print(df.groupby('g').ok.agg(['sum','size']))

