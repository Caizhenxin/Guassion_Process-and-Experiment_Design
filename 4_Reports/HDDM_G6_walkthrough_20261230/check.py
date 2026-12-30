import numpy as np,pandas as pd,arviz as az,hddm,wfpt
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
np.random.seed(603)
chains=[]
for i in range(1,5):
 x=pd.read_csv(f'main/chain{i}.csv')
 assert x.shape==(1500,47)
 # 同一行才是一次联合抽样
 x['delta']=x['v(1)']-x['v(0)']
 chains.append(x)
draws={k:np.stack([c[k].values for c in chains]) for k in x}
r=az.summary(az.from_dict(posterior=draws),round_to='none')
for k,y in draws.items():
 r.loc[k,['lo','median','hi','prob_gt0']]=[*np.quantile(y,[.025,.5,.975]),(y>0).mean()]
r['ok']=(r.r_hat<=1.01)&(r.ess_bulk>=400)&(r.ess_tail>=400)
r.to_csv('diagnostics.csv')
keys=['v(0)','v(1)','delta','a','t']
r.loc[keys].to_csv('parameters.csv')
print(r.loc[keys].to_string(),r[~r.ok].index)
fig,axs=plt.subplots(5,1,figsize=(11,8),layout='constrained')
for ax,k in zip(axs,keys):
 ax.plot(draws[k].T,lw=.45,alpha=.75)
 ax.set_ylabel(k)
axs[0].legend(['1','2','3','4'],ncol=4)
fig.savefig('trace.png',dpi=140)
# 每次重新模拟相同人数、各人各条件相同试次数
d=pd.read_csv('input.csv')
def stats(y):
 return [(y>0).mean(),*np.quantile(abs(y),[.1,.5,.9]),(abs(y)<.7).mean(),(abs(y)>2).mean()]
out=[]
for j,g in d.groupby('identity'):
 obs=stats(g.rt.values*(2*g.response.values-1))
 reps=[]
 for c in chains:
  for _,row in c.sample(100).iterrows():
   y=np.concatenate([wfpt.gen_rts_from_cdf(row[f'v_subj({j}).{u}'],0,row[f'a_subj.{u}'],.5,0,row[f't_subj.{u}'],0,int(n),-5,5,.001) for u,n in g.groupby('subj_idx').size().items()])
   noise=np.random.rand(len(y))<.05
   y[noise]=np.random.uniform(-5,5,noise.sum())
   reps.append(stats(y))
 for name,o,(l,m,h) in zip(['acc','p10','p50','p90','early','late'],obs,np.quantile(reps,[.025,.5,.975],axis=0).T):
  out.append([j,name,o,l,m,h,l<=o<=h])
p=pd.DataFrame(out,columns=['identity','metric','observed','lo','median','hi','covered'])
p.to_csv('ppc.csv',index=False)
print(p)
