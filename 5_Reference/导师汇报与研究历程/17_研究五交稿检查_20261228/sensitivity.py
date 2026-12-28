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
name='Zhang_2023_NeuroImage_Exp1'
src[name]=get(backup)[name]
old=pd.read_csv(folder/'spe_level_summary_lit.csv')
lit=old[old.other_identity.eq('Stranger')&old.dRT_mean.notna()&old.dACC_mean.notna()]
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
z.to_csv(d/'reference71.csv',index=False)
pd.DataFrame(paired,columns=['dataset','nMain','nPractice','nPaired','rtMain','rtPractice','pairedMain','pairedPractice']).to_csv(d/'paired.csv',index=False)
assert np.allclose(z.dRT,lit.dRT_mean) and np.allclose(z.dACC,lit.dACC_mean)
print(len(z),z.study.nunique(),z[['nRT','nACC','nBoth','acc0_noRT','acc1_noRT','label_diff']].sum())

