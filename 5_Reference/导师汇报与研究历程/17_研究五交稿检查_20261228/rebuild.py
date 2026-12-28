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
orig=pd.read_csv(folder/'spe_subject_level_lit.csv',dtype={'subject':str})
main=get(db);bak=get(backup)
manifest=[];out=[];tested={};events=[];pr=[]
for lib,inputs in [('main',main),('backup',bak)]:
 for lid,paths in inputs.items():
    key=tuple(sha(p) for p in paths)
    for path,h in zip(paths,key):manifest.append([lib,lid,path.relative_to(db if lib=='main' else backup),h])
    if key in tested:
        for z in tested[key]:out.append(dict(z,lib=lib))
        continue
    raw=pe['read_clean'](paths)
    miss={'Subject','Matching','Shape_Standardized_Identity','RT_ms','ACC'}-set(raw)
    base=dict(lib=lib,dataset=lid,folder=paths[0].relative_to(db if lib=='main' else backup).parts[1],rows=len(raw))
    tested[key]=[]
    def save(**kw):
        rec={**base,**kw};tested[key].append(rec);out.append(rec)
    if miss:save(reason='missing '+','.join(sorted(miss)));continue
    spec=pe['PRACTICE_AXIS_SPECS'].get(lid)
    def calc(dat,level):
        x=pe['prep_trials'](dat);x['Level']=level
        return x,pe['compute_subject_level_spe'](x,'Level',5)
    q,w=calc(raw,'all')
    if w.empty:save(reason='no self / empty',ids=','.join(sorted(q.Identity.unique())[:9]));continue
    old=orig[orig.dataset==lid]
    for k,part in w.groupby('comparison_identity'):
        previous=old[old.other_identity==k]
        new=part.set_index('Subject')[['SPE_RT','SPE_ACC']].sort_index()
        prev=previous.set_index('subject')[['dRT','dACC']].sort_index()
        same=prev.index.equals(new.index) and np.allclose(prev.values,new.values,atol=1e-8,rtol=0,equal_nan=True)
        a=q[q.Identity.isin(['Self',k]) & q.is_matching & q.is_valid_resp]
        save(reason='computed',other=k,n=len(new),nRT=new.SPE_RT.count(),nACC=new.SPE_ACC.count(),rt=new.SPE_RT.mean(),acc=new.SPE_ACC.mean(),matches_saved=same,acc_trials=len(a),missingRT=a.RT_num.isna().sum(),zeroRT=(a.RT_num<=0).sum(),acc0missingRT=((a.ACC_num==0)&(a.RT_num.isna()|a.RT_num.le(0))).sum(),subject_na=raw.Subject.isna().sum())
    if spec and spec[0] in raw:
        levels=raw[spec[0]].astype(str).str.strip().str.lower().map(spec[1])
        if levels.nunique()==2:
            z,sp=calc(raw[levels.notna()],levels.dropna())
            if not sp.empty:
                for (lev,k),xx in sp.groupby(['Level','comparison_identity']):
                    pr.append([lib,lid,k,lev,xx.SPE_RT.mean(),xx.SPE_ACC.mean(),xx.SPE_RT.count()])
            if (levels=='main').any():
                z,sp=calc(raw[levels=='main'],'main')
                if not sp.empty:
                    x=sp[sp.comparison_identity=='Stranger']
                    events.append([lib,lid,(levels=='practice').sum(),(levels=='main').sum(),x.SPE_RT.mean(),x.SPE_ACC.mean()])
    if len(tested)%20==0:print(lib,len(tested),flush=True)
pd.DataFrame(manifest,columns=['library','dataset','file','sha256']).to_csv(d/'manifest.csv',index=False)
pd.DataFrame(out).to_csv(d/'by_dataset.csv',index=False)
pd.DataFrame(events,columns=['lib','dataset','practice','main','rt','acc']).to_csv(d/'main_only.csv',index=False)
pd.DataFrame(pr,columns=['lib','dataset','other','level','rt','acc','nRT']).to_csv(d/'practice.csv',index=False)

