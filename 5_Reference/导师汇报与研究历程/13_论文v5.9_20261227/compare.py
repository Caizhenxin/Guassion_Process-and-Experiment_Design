from pathlib import Path
import numpy as np,pandas as pd,sys
d=Path(__file__).resolve().parent
sys.path.insert(0,'1_Code/Python_for_Check/TenRules_Revision_20260912')
import model_comparison_frozen6 as m
c=d.parent/'12_配置C修正_20261227/run01'
x=pd.read_csv(c/'audit.csv').set_index('g')
v=pd.read_csv(c/'core.csv').pivot(index='g',columns='param',values='mean')
assert list(x.index)==list(range(3,9)) and list(x.original)==[3,4,5,6,8,9] and x.n.sum()==65
df=pd.DataFrame(dict(group_id=x.index,source_group_ids=x.index,condition_id=x.index,P=x.P,T_ms=x['T']*1000,W_ms=x.W*1000,M_ms=(x['T']+x.W)*1000,n_subjects=x.n,v_self_mean=v['v(1)'],v_stranger_mean=v['v(0)'],a_mean=v.a,t_mean=v.t,z_mean=v.z,SPE_v=v.SPE_v)).reset_index(drop=True)
assert np.allclose(df.v_self_mean-df.v_stranger_mean,df.SPE_v)
df.to_csv(d/'conditions.csv',index=False)
out=[]
for g in df.group_id:
 for name in m.MODEL_NAMES:
  test=df[df.group_id==g]
  model=m.fresh_model(name,42,80,8,2).fit(df[df.group_id!=g])
  y=model.predict(test)
  for t in m.TARGETS:
   out.append([g,name,t,test[t+'_mean'].iloc[0],np.asarray(y[t]).ravel()[0]])
 print(g,flush=True)
r=pd.DataFrame(out,columns=['g','model','target','obs','pred'])
assert len(r)==72 and not r.isna().any().any()
r.to_csv(d/'folds.csv',index=False)
s=r.assign(se=(r.obs-r.pred)**2).groupby(['model','target']).se.mean().unstack()[m.TARGETS]**.5
s['aggregate']=s.mean(axis=1)
print(s)
s.to_csv(d/'scores.csv')
pd.Series(m.SigmoidModel(seed=42,maxiter=80,popsize=8).fit(df).cp).to_csv(d/'cp.csv')
