import numpy as np,pandas as pd,sys,os,json
from pathlib import Path
base=Path(__file__).resolve().parent
root=base.parents[2]
d=base/sys.argv[1]
src=root/'2_Data/Generate_Data/Omission_Sensitivity'
a=pd.read_csv(d/'audit.csv')
import subprocess
for z in a.itertuples():
    loc=d/f'{z.method}{z.g}'
    if not z.reused:
        m=json.loads((loc/'fit_meta.json').read_text())
        assert [m[k] for k in ['p_outlier','chains','draws','burn','seed','n_trials','n_subjects']]==[0,4,8000,2000,42,z.trials,z.n]
    assert (loc/'fit_chains.npz').exists()
subprocess.run(['docker','run','--rm','--network=none','-e','OPENBLAS_NUM_THREADS=1','-v',d.as_posix()+':/work','-v',base.as_posix()+':/scripts:ro',json.loads((d/'run.json').read_text())['image'],'python','-B','-u','/scripts/diagnose.py'],check=True)
core=pd.read_csv(d/'core.csv')
diagn=pd.read_csv(d/'diagnostics.csv')
groups=diagn.groupby(['g','method']).agg(n=('ok','size'),passed=('ok','sum'),maxR=('rhat','max'),minB=('bulk','min'),minT=('tail','min')).reset_index()
groups.to_csv(d/'diagnostic_summary.csv',index=False)
old=pd.read_csv(src/'sensitivity_comparison.csv').rename(columns={'group_id':'g','parameter':'param','delta':'old_delta','censor_mean':'old_censor','drop_mean':'old_drop'})
old['g']=old.g.astype(int)
data=old[['g','param','old_censor','old_drop','old_delta']].copy()
assert np.allclose(old.old_delta,old.old_drop-old.old_censor)
for method in ['censor','drop']:
    x=core[core.method==method].drop(columns='method').set_index(['g','param']).add_prefix(method+'_').reset_index()
    data=data.merge(x,on=['g','param'],validate='1:1')
data=data.merge(pd.read_csv(d/'source_change.csv').query("method=='censor'")[['g','old_om_pct','new_om_pct']],on='g')
data['delta']=data.drop_mean-data.censor_mean
data['change']=data.delta-data.old_delta
data['overlap']=(data.drop_lo<=data.censor_hi)&(data.censor_lo<=data.drop_hi)
data['both_ok']=data.censor_ok & data.drop_ok
assert len(data)==48 and data.both_ok.notna().all()
for g,xx in data.groupby('g'):
    y=xx.set_index('param')
    assert np.isclose(y.loc['SPE_v','delta'],y.loc['v_self','delta']-y.loc['v_stranger','delta'])
data.to_csv(d/'comparison.csv',index=False)
print(groups.to_string(index=False))
print(data.query("param in ['v_self','SPE_v']")[['g','param','old_delta','censor_mean','drop_mean','delta','change','both_ok']].round(4).to_string(index=False))

