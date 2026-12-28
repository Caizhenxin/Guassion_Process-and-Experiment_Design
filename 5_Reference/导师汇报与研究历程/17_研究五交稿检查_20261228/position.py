from pathlib import Path
import pandas as pd,numpy as np,hashlib,runpy,sys,json,contextlib,io
from scipy import stats
d=Path(__file__).resolve().parent
root=d.parents[2]
db=root.parent/'SPE_Database'
backup=root.parent/'SPE_Database_backup'
external=backup/'Datasets/11_Practice-Effect/practice_effect_workflow.py'
pe=runpy.run_path(str(external))
folder=root/'2_Data/Real_Data/_spe_baseline'
def get(lib):
 fn=pe['find_logical_datasets'];fn.__globals__['DATA_ROOT']=lib/'1_Data'
 return fn()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

base=root
data=base/'2_Data/Real_Data'
sys.path[:0]=[str(base/'1_Code'/s) for s in ['DDM_Core','Experiment']]
import stage8_run as S
from mapping import MappingParams
parts=json.loads((data/'New_Design/_pipeline/stage8_phase_a/participants.json').read_text(encoding='utf8'))
with contextlib.redirect_stdout(io.StringIO()):
 people,rej=S.collect([Path(q['path']) for q in parts],None,MappingParams(shape_model="lin"))
assert len(people)==29 and not rej
extra=[];frames=[];effects=[]
for i,person in enumerate(people):
 t=person['tr']
 resp=np.array(t['omission'])==0
 m=np.array(t['is_match'])==1
 sf=np.array(t['is_self'])==1
 correct=(np.array(t['side'])==1)==m
 rt=np.asarray(t['rt'])*1000
 frames.append(pd.DataFrame(dict(Subject=str(i),Level="all",Matching=np.where(m,'matching','nonmatching'),
  Shape_Standardized_Identity=np.where(sf,'Self','Stranger'),RT_ms=np.where(resp,rt,np.nan),ACC=np.where(resp,correct,np.nan))))
 def diff(k):
  return np.median(rt[~sf&k])-np.median(rt[sf&k]), np.mean(correct[sf&k])-np.mean(correct[~sf&k])
 k=resp&m&correct
 extra.append([diff(k)[0],rt[k&~sf].mean()-rt[k&sf].mean(),(correct&resp)[sf&m].mean()-(correct&resp)[~sf&m].mean()])
 effects.append([*diff(resp),*diff(resp&m),*diff(resp&~m),*diff(resp&correct)[:1]])
a=pd.concat(frames,ignore_index=True)

q=pe['prep_trials'](a)
w=pe['compute_subject_level_spe'](q,'Level',5)
print(len(a),a.ACC.count(),a[a.Matching=='matching'].ACC.count(),q.is_rt_trial.sum(),q.RT_trim.count())
e=np.array(effects).T
u=np.array(extra).T
s=[]
for k,v in zip(['all median','all ACC','matching median','matching ACC','correct median','correct mean','trimmed mean','trimmed rule ACC','omission as error ACC'],[*e[:4],*u[:2],w.SPE_RT,w.SPE_ACC,u[2]]):
 assert len(v)==29 and np.isfinite(v).all()
 h=stats.sem(v)*stats.t.ppf(.975,28)
 s.append([k,v.mean(),v.mean()-h,v.mean()+h])
t=pd.DataFrame(s,columns=['rule','mean','lo','hi']);print(t.round(5));t.to_csv(d/'experiment.csv',index=False)
r=pd.read_csv(d/'reference71.csv');x=pd.read_csv(d/'by_dataset.csv')
out=[]
def row(name,f,rt='dRT',acc='dACC'):
 a=[name]
 for col,v,old in [(rt,w.SPE_RT.mean(),e[0].mean()),(acc,w.SPE_ACC.mean(),e[1].mean())]:
  b=f[col].dropna()
  a.extend([len(b),b.median(),stats.percentileofscore(b,v,kind='mean'),stats.percentileofscore(b,old,kind='mean')])
 out.append(a)
row('historical',r)
for l,g in x[x.other=='Stranger'].groupby('lib'):row(l,g,'rt','acc')
row('common persons',r,'rt_shared','acc_shared')
row('positive RT',r,'dRT','acc_validRT')
row('self task & known main',r,'mainRT','mainACC')
row('folder',r.groupby('study')[['dRT','dACC']].mean())
row('omit flagged 4',r[r.label_diff==0])
row('combined',r[(r.label_diff==0)&~r.dataset.str.startswith('Zhang_2023_Neuro')],'mainRT','mainACC_RT')
meta=pd.read_csv(d/'sources.csv')
g=r[r.dataset.isin(meta[meta.Stim_Type.eq('geometric shape')].dataset)]
row('geometric',g)
row('geometric restricted',g[(g.label_diff==0)&(g.label_n>0)&~g.dataset.str.startswith('Zhang_2023_Neuro')],'mainRT','mainACC_RT')
row('journal',r[r.dataset.isin(meta[meta.PubType.eq('Journal')].dataset)])
t=pd.DataFrame(out,columns=['rule','nRT','medianRT','rankRT','oldRT','nACC','medianACC','rankACC','oldACC'])
print(t.round(4).to_string(index=False));t.to_csv(d/'position.csv',index=False)
print(r.stage.value_counts(),r.label_n.eq(0).sum(),r.mixed.sum(),r.dRT.gt(0).sum(),r.dACC.gt(0).sum())

