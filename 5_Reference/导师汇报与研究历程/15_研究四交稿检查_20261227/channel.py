from pathlib import Path
import os,sys,contextlib,io,runpy,json
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from unittest.mock import patch
for key in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
import numpy as np,pandas as pd
base=Path(__file__).resolve().parent
root=base.parents[2]
def worker(task):
    label,edits=task
    c=runpy.run_path(str(root/'1_Code/DDM_Core/_scratch/_v54_channel_source_29.py'))
    parts=json.loads(c['PARTS'].read_text(encoding='utf8'))
    with contextlib.redirect_stdout(io.StringIO()):
        people,rej=c['S'].collect([Path(p['path']) for p in parts],None,c['MappingParams'](shape_model='lin'))
        assert len(people)==29 and not rej
        group=[p for p in people if int(p['group'])==2]
        assert len(group)==6
        p=group[0];u,n=c['cells_from_design'](p['tr'])
        assert len(n)==48 and set(u[:,0])=={8}
        params=replace(c['group_params']('2',p['t0_bounds']),beta_P=0.,beta_SP=0.,P_ref=30.,**edits)
        orig=c['TP'].sample_step
        def fixed(v,v2,*args,**kwargs):
            assert np.isclose(v2,.8*v)
            return orig(v,v,*args,**kwargs)
        with patch.object(c['TP'],'sample_step',fixed):
            z=c['report'](label,*c['sim'](u,n,params,seed=11))
        def flat(k):return np.concatenate([np.asarray(x['tr'][k]) for x in group])
        resp=flat('omission')==0
        m=flat('is_match')==1
        observed=c['report']('observed',flat('rt')[resp],((flat('side')==1)==m)[resp],flat('is_self')[resp],m[resp])
    def vals(y):return [-y['d_rt_match'],-y['d_rt_nonmatch'],y['d_acc_match'],y['d_acc_nonmatch']]
    return [label,*vals(z)],['observed',*vals(observed)]
if __name__=='__main__':
    tasks=[('full',{}),('no_start',dict(dz_S=0)),('no_beta_S',dict(beta_S=0)),('no_beta_ST',dict(beta_ST=0)),('none',dict(dz_S=0,beta_S=0,beta_ST=0)),('no_drift_identity',dict(beta_S=0,beta_ST=0))]
    with ProcessPoolExecutor(6) as pool:res=list(pool.map(worker,tasks))
    a=pd.DataFrame([x[0] for x in res]+[res[0][1]],columns=['setting','match_ms','nonmatch_ms','match_acc','nonmatch_acc'])
    a.to_csv(base/'channel.csv',index=False)
    print(a.round(4).to_string(index=False))
