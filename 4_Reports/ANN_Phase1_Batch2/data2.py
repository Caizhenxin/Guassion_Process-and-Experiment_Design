from pathlib import Path
import pandas as pd,numpy as np,json,hashlib,itertools
from sklearn.model_selection import StratifiedKFold
root=Path(__file__).resolve().parents[2]/'2_Data/Real_Data/New_Design'
levels=[[0,8,32,120],[33,83,150,250],[800,1200,1800],[0,1],[0,1]]
grid=np.array(list(itertools.product(*levels)))
p,t,w,m,i=grid.T
def load(n):
 files=sorted(root.glob('Condition*/*.csv'))
 roster=root/'_pipeline/stage8_phase_a/participants.json'
 parts=pd.DataFrame(json.loads(roster.read_text('utf8')))
 main=set(zip(parts.group,parts.subject.astype(int)))
 x=pd.concat([pd.read_csv(f) for f in files],ignore_index=True).query("stage=='formal'").copy()
 x['uid']=list(zip(x.groupID,x.subjectID))
 x['sf']=x.Label.eq('self')
 x['m']=x.CorrectKey.eq(np.array(list('fjjf'))[(x.subjectID-1)%4])
 x['resp']=x.Response.notna()
 x['hit']=x.Response.eq(x.CorrectKey)
 assert (x.m==((x.Shape==np.where(x.subjectID%2==0,'square','circle'))==x.sf)).all()
 assert (x.hit==x.Correct.eq(1)).all() and x.resp.equals(x.RT.notna())
 x['w']=(x.W*1000).round(-1).astype(int);x['t']=(x['T']*1000).round().astype(int)
 assert x.groupby(['uid','w','t','sf','m']).size().eq(12).all()
 assert x.uid.nunique()==55 and len(x)==31680 and not x.duplicated(['uid','trialID']).any()
 if n==29:x=x[x.uid.isin(main)].copy()
 x['id']=pd.factorize(x.uid,sort=True)[0]
 group=x.groupby('id').P.first().values
 assert len(group)==n
 early=x.RT.lt(.2);bad=(x.stimulus_dur_actual-x['T']).abs()>.0167
 audit=[n,len(x),early.sum(),bad.sum(),(early&bad).sum()]
 x=x[~early & ~bad].copy()
 audit+=[len(x),x.resp.sum(),(~x.resp).sum(),(x.resp&~x.hit).sum()]
 if n==29:assert audit[5:8]==[16537,13541,2996]
 keys=dict(zip(map(tuple,grid),range(192)))
 x['cell']=[keys[k] for k in zip(x.P,x.t,x.w,x.m,x.sf)]
 x['ms']=1000*x.RT
 b=np.floor((x.ms.fillna(200)-200)/50).astype(int)
 x['y']=np.where(x.resp,1+b+32*x.hit,0)
 assert (x.ms.fillna(200)<x.w).all()
 counts=np.zeros((n,192,65),dtype=np.float32)
 np.add.at(counts,(x.id,x.cell,x.y),1)
 assert counts.sum()==len(x) and (counts.sum((0,2))>0).all()
 return counts,group,audit,x
def splits(group):
 for j in range(48):yield 'design',str(j),np.broadcast_to(np.arange(192)//4==j,(len(group),192))
 for k,name in enumerate('PTW'):
  for v in levels[k]:yield name,str(v),np.broadcast_to(grid[:,k]==v,(len(group),192))
 for j,(_,test) in enumerate(StratifiedKFold(5,shuffle=True,random_state=20261228).split(group,group)):
  yield 'person',str(j),np.broadcast_to(np.isin(np.arange(len(group)),test)[:,None],(len(group),192))
if __name__=='__main__':
 out=[]
 for n in [55,29]:
  c,g,a,x=load(n);print(a);out.append(a)
  assert all(np.array([mask for name,j,mask in splits(g) if name==k]).sum(0).min()==1 for k in ['design','P','T','W','person'])
 pd.DataFrame(out,columns='n raw early duration overlap retained responses omissions errors'.split()).to_csv('audit.csv',index=False)
 print('source digest',hashlib.sha256(b''.join(f.read_bytes() for f in sorted(root.glob('Condition*/*.csv')))).hexdigest())
