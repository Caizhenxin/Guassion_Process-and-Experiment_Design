from study import *
from scipy.stats import pearsonr
rng=np.random.default_rng(4312)
form=cells(f)
targets=[];pred=[];checks=[];ind=[]
for p in [0,8,32,120,-1]:
 ids=f.loc[f.P.eq(p) if p>=0 else f.P.gt(0),'u'].unique()
 for m in [0,1,2]:
  for k in ['acc','rt','crt','rightall','omit']:
   targets.append([p,m,k,*stat(spe(form,k,m).loc[ids])])
save(pd.DataFrame(targets,columns=['P','M','metric']+stats),'formal')
def design(X,group):
 # rows of linear smoother. No outcome or feature of the test subject enters training.
 n=len(group);same=group[:,None]==group[None,:]
 G=same/same.sum(1)[:,None];N=(same-np.eye(n))/(same.sum(1)-1)[:,None]
 A=N.copy()
 for i in range(n):
  train=np.arange(n)!=i
  z=X.copy()
  means=np.array([np.nanmedian(col) if np.isfinite(col).any() else 0. for col in z[train].T])
  z=np.where(np.isnan(z),np.nan_to_num(means),z)
  C=G.copy();C[:,i]=0;C/=C.sum(1,keepdims=True)
  z=z-C@z
  scale=np.sqrt((z[train]**2).mean(0))
  z/=np.where(scale>1e-8,scale,1.)
  r=z[train];v=r@np.linalg.solve(r.T@r+train.sum()*np.eye(r.shape[1]),z[i])
  A[i]+=v@(np.eye(n)-C)[train]
 assert np.allclose(A.diagonal(),0) and np.allclose(A.sum(1),1)
 return A,N,(np.ones((n,n))-np.eye(n))/(n-1)
def make(c,m):
 return pd.DataFrame({k:spe(c,k,m) for k in ['rt','acc','omit','success']})
for window,d in [('first8',a[a.trialID<=8]),('first32',a[(a.P>=32)&(a.trialID<=32)]),('full',a),('P120',a[a.P==120])]:
 c=cells(d);ids=c.index;g=groups.loc[ids].to_numpy();n=len(g)
 early=d.trialID<=d.groupby('u').trialID.transform('max')/2
 b,e=cells(d[early]),cells(d[~early])
 perms=np.tile(np.arange(n),(4999,1))
 for j in np.unique(g):
  ix=np.where(g==j)[0]
  perms[:,ix]=ix[rng.random((len(perms),len(ix))).argsort(1)]
 for m in [1,0,2]:
  features=make(c,m)
  change=make(e,m)-make(b,m)
  for k in ['rt','acc','crt','rightall']:
   y=spe(form,k,m).loc[ids].values
   if not np.isfinite(y).all():continue
   Q=np.vstack([y,y[perms]])
   anchor='rt' if k in ['rt','crt'] else 'acc'
   v=features[anchor];valid=v.notna()
   cor=pearsonr(v[valid],y[valid]).statistic if valid.sum()>3 else np.nan
   checks.append([window,m,k,n,valid.sum(),cor,v.mean(),y.mean(),*features.notna().sum().values])
   for kind,z in [('level',features),('same',features[[anchor]]),('growth',pd.concat([features,change],axis=1)),('change',change)]:
    A,N,H=design(z.to_numpy(),g)
    err=Q-Q@A.T
    ref=Q-Q@N.T
    gain=(ref**2-err**2).mean(1)
    pv=(gain>=gain[0]-1e-10).mean()
    rm=lambda v:np.sqrt(np.mean(v**2))
    row=[window,m,k,kind,n,rm(y-H@y),rm(ref[0]),rm(err[0]),rm(ref[0])-rm(err[0]),1-rm(err[0])**2/rm(ref[0])**2,np.mean(np.abs(ref[0])),np.mean(abs(err[0])),np.mean(abs(err[0])<abs(ref[0])),pv]
    pred.append(row)
    if window!='P120' and k in ['rt','acc'] and kind in ['level','growth']:
     for i in range(n):ind.append([window,m,k,kind,int(g[i]),int(ids[i])+1,y[i],(N@y)[i],(A@y)[i]])
df=pd.DataFrame(pred,columns='window M metric model n grand_rmse group_rmse rmse gain relativeR2 group_mae mae win_fraction p_perm'.split())
core=df.window.isin(['first8','full'])&df.M.ne(2)&df.metric.isin(['acc','rt'])&df.model.eq('level')
df.loc[core,'holm8']=multipletests(df.loc[core,'p_perm'],method='holm')[1]
save(df,'prediction')
save(pd.DataFrame(checks,columns='window M metric n valid_same r mean_practice mean_formal availableRT availableACC availableOmit availableFeedback'.split()),'coverage')
save(pd.DataFrame(ind,columns='window M metric model P local_index observed group_mean predicted'.split()),'oof_local')
print(df[core|((df.window=='first32')&(df.model=='level')&(df.M!=2)&df.metric.isin(['acc','rt']))].round(3).to_string(index=False))
print(df.query("model=='growth' and window=='full' and M!=2 and metric in ['rt','acc']").round(3).to_string(index=False))

