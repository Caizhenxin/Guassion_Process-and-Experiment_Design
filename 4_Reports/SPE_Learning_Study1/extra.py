from study import *
# Within-person change using all exposure numbers, not just the first and last bins
rows=[];overall=[]
for name,d in [('common32',a[(a.P>=32)&(a.trialID<=32)]),('P32',a[a.P==32]),('P120',a[a.P==120]),('P8',a[a.P==8])]:
 for k in ['success','acc','omit','rt','crt']:
  def slope(r):
   z=r[k].dropna()
   if len(z)<3:return np.nan
   return np.polyfit(np.log2(r.loc[z.index,'bin4']+1),z,1)[0]
  ss=pd.Series({key:slope(r) for key,r in d.groupby(['u','M','S'])}).unstack([1,2])
  ss=pd.concat({k:ss},axis=1)
  if name!='P8':
   for m in [0,1,2]:rows.append([name,k,m,*stat(spe(ss,k,m))])
  bsize={'common32':16,'P32':16,'P120':40,'P8':4}[name]
  z=d.groupby(['u',(d.trialID-1)//bsize])[k].agg('median' if k.endswith('rt') else 'mean').unstack()
  for j in z.columns:overall.append([name,k,j+1,'mean',*stat(z[j])])
  overall.append([name,k,0,'change',*stat(z.iloc[:,-1]-z[0])])
z=pd.DataFrame(rows,columns=['window','metric','M']+stats)
z['holm']=multipletests(z.p_t.fillna(1),method='holm')[1]
save(z,'slope')
u=pd.DataFrame(overall,columns=['window','metric','part','summary']+stats)
save(u,'overall')
print(u[u.window=='P120'].round(2).to_string(index=False))
print(z.query('window=="P120"').round(2).to_string(index=False))
# Check adjacent identical-pair transitions against shuffled order in same subject, cell and practice segment.
# Shuffle each cell in blocks of 4 appearances (P32) or 10 (P120), keeping boundary transitions out.
rgen=np.random.default_rng(516)
res=[]
for P,width in [(32,4),(120,10)]:
 b=a[a.P==P].sort_values(['u','M','S','trialID'])
 fb=b.feedback.map({'ok':1,'error':2,'slow':3,'fast':4}).to_numpy().reshape(-1,width)
 mm=b.M.to_numpy().reshape(-1,width)[:,0]
 mats=[fb[None]]+[np.take_along_axis(fb[None],rgen.random((100,*fb.shape)).argsort(axis=2),axis=2) for _ in range(49)]
 seq=np.concatenate(mats)
 for m in [-1,0,1]:
  mat=seq if m<0 else seq[:,mm==m,:]
  for h,label in [(2,'error'),(3,'slow')]:
   for t,target in [(1,'success'),(3,'omit')]:
    def rate(prev):
     mask=mat[:,:,:-1]==prev
     return 100*((mat[:,:,1:]==t)&mask).sum((1,2))/mask.sum((1,2))
    gap=rate(h)-rate(1);null=gap[1:]
    res.append([P,m,label,target,gap[0],np.mean(null),*np.percentile(null,[2.5,97.5]),(np.abs(gap-np.mean(null))>=abs(gap[0]-np.mean(null))).mean()])
save(pd.DataFrame(res,columns='P M previous_vs_ok next observed shuffled lo hi p'.split()),'feedback_shuffle')
print(pd.DataFrame(res).query('index in [0,2,12,14]').round(2))
