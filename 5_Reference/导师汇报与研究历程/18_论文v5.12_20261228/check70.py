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
src=get(db)
old=pd.read_csv(d/'by_dataset.csv').rename(columns={'rt':'dRT_mean','acc':'dACC_mean'})
lit=old[old.other.eq('Stranger')&old.dRT_mean.notna()&old.dACC_mean.notna()]
assert len(lit)==70
def cell(df,metric):
 c=df.groupby(['Subject','Identity'])[metric].agg(['count','mean'])
 v=c[c['count']>=5]['mean'].unstack().reindex(columns=['Self','Stranger'])
 return (v.Stranger-v.Self).dropna()*(-1 if metric=='ACC_num' else 1)
rows=[];paired=[]
for lid in lit.dataset:
 paths=src[lid]
 raw=pe['read_clean'](paths,want=['Subject','Matching','Shape_Standardized_Identity','Label_Standardized_Identity','RT_ms','ACC','Phase','Practice','Session','Task','Response'])
 q=pe['prep_trials'](raw)
 a=q[q.is_matching&q.is_valid_resp&q.Identity.isin(['Self','Stranger'])]
 rt=cell(q[q.RT_trim.notna()],'RT_trim')
 ac=cell(a,'ACC_num')
 usable=cell(a[a.RT_num.gt(0)&np.isfinite(a.RT_num)],'ACC_num')
 inter=rt.index.intersection(ac.index)
 sp=pe['PRACTICE_AXIS_SPECS'].get(lid)
 stage='unknown';nr=0
 if lid=='Hu_2023_psyarxiv_Exp4a':sp=('Phase',{'practice':'practice','formal':'main'})
 if not sp and 'Phase' in raw and raw.Phase.astype(str).str.lower().eq('practice').any():sp=('Phase',{'practice':'practice','formal':'main','main':'main'})
 if sp and sp[0] in raw:
    levels=raw[sp[0]].astype(str).str.strip().str.lower().map(sp[1])
    if levels.nunique()==2:
        stage='mapped';nr=(levels=='practice').sum()
        w=pe['compute_subject_level_spe'](q.assign(Level=levels),'Level',5)
        w=w[w.comparison_identity=='Stranger'].pivot(index='Subject',columns='Level',values='SPE_RT').reindex(columns=['main','practice'])
        z=w.dropna()
        paired.append([lid,w.main.count(),w.practice.count(),len(z),w.main.mean(),w.practice.mean(),z.main.mean(),z.practice.mean()])
        raw=raw[levels=='main']
 mix=(a.Task!='self-matching').sum()
 raw=raw[raw.Task.eq('self-matching')]
 r=pe['prep_trials'](raw)
 test=cell(r[r.RT_trim.notna()],'RT_trim');b=r[r.is_matching&r.is_valid_resp]
 acc=cell(b,'ACC_num');acc2=cell(b[b.RT_num.gt(0)&np.isfinite(b.RT_num)],'ACC_num')
 labels=a['Label_Standardized_Identity'].dropna() if 'Label_Standardized_Identity' in a else pd.Series(dtype=str)
 def codes(k):return '|'.join(sorted(map(str,q[k].dropna().unique())))[:170] if k in q else ''
 rows.append(dict(dataset=lid,study=paths[0].parents[len(paths[0].parts)-paths[0].parts.index('1_Data')-3].name,mixed=mix,nRT=len(rt),nACC=len(ac),nBoth=len(inter),dRT=rt.mean(),dACC=ac.mean(),dz=rt.mean()/rt.std(),rt_shared=rt.loc[inter].mean(),acc_shared=ac.loc[inter].mean(),acc_validRT=usable.mean(),acc0_noRT=(a.ACC_num.eq(0)&~a.RT_num.gt(0)).sum(),acc1_noRT=(a.ACC_num.eq(1)&~a.RT_num.gt(0)).sum(),label_n=len(labels),label_diff=(a.loc[labels.index,'Identity']!=labels).sum(),task=codes('Task'),phases=codes('Phase'),practice=codes('Practice'),stage=stage,n_practice=nr,mainRT=test.mean(),mainACC=acc.mean(),mainACC_RT=acc2.mean()))
z=pd.DataFrame(rows)
z.to_csv(d/'reference70.csv',index=False)
pd.DataFrame(paired,columns=['dataset','nMain','nPractice','nPaired','rtMain','rtPractice','pairedMain','pairedPractice']).to_csv(d/'paired.csv',index=False)
assert np.allclose(z.dRT,lit.dRT_mean) and np.allclose(z.dACC,lit.dACC_mean)
print(len(z),z.study.nunique(),z[['nRT','nACC','nBoth','acc0_noRT','acc1_noRT','label_diff']].sum())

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

r=pd.read_csv(d/'reference70.csv')
out=[]
for lib in (db,):
 m=pd.read_csv(lib/'1_Data/Dataset_inf.csv',encoding_errors='replace')
 for t in r.itertuples():
  exp=t.dataset.split('_Exp')[-1]
  k=m[(m.Folder_Name==t.study)&(m.Exp.astype(str).str.lower()==exp.lower())]
  if not len(k):print(t.dataset,m[m.Folder_Name==t.study].Exp.tolist())
  def val(h):return '|'.join(k[h].dropna().astype(str).unique())
  out.append([t.dataset,lib.name,len(k),*[val(h) for h in ['DOI','PubType','Stim_Type','License','Valid_Subj']],t.nRT,t.nACC,t.label_diff,t.mixed])
a=pd.DataFrame(out,columns=['dataset','lib','index_rows','DOI','PubType','Stim_Type','License','index_valid','nRT','nACC','label_diff','mixed'])
a.to_csv(d/'sources.csv',index=False,encoding='utf-8-sig')
print(a.index_rows.value_counts(),a.Stim_Type.value_counts(),a.PubType.value_counts())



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
r=pd.read_csv(d/'reference70.csv');x=pd.read_csv(d/'by_dataset.csv')
out=[]
def row(name,f,rt='dRT',acc='dACC'):
 a=[name]
 for col,v,old in [(rt,w.SPE_RT.mean(),e[0].mean()),(acc,w.SPE_ACC.mean(),e[1].mean())]:
  b=f[col].dropna()
  a.extend([len(b),b.median(),stats.percentileofscore(b,v,kind='mean'),stats.percentileofscore(b,old,kind='mean')])
 out.append(a)
row('baseline',r)

row('common persons',r,'rt_shared','acc_shared')
row('positive RT',r,'dRT','acc_validRT')
row('self task & known main',r,'mainRT','mainACC')
row('folder',r.groupby('study')[['dRT','dACC']].mean())
row('omit flagged 4',r[r.label_diff==0])
row('combined',r[(r.label_diff==0)],'mainRT','mainACC_RT')
meta=pd.read_csv(d/'sources.csv')
g=r[r.dataset.isin(meta[meta.Stim_Type.eq('geometric shape')].dataset)]
row('geometric',g)
row('geometric restricted',g[(g.label_diff==0)&(g.label_n>0)],'mainRT','mainACC_RT')
row('journal',r[r.dataset.isin(meta[meta.PubType.eq('Journal')].dataset)])
t=pd.DataFrame(out,columns=['rule','nRT','medianRT','rankRT','oldRT','nACC','medianACC','rankACC','oldACC'])
print(t.round(4).to_string(index=False));t.to_csv(d/'position.csv',index=False)
print(r.stage.value_counts(),r.label_n.eq(0).sum(),r.mixed.sum(),r.dRT.gt(0).sum(),r.dACC.gt(0).sum())



