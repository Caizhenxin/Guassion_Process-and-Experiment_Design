from pathlib import Path
import numpy as np, pandas as pd,sys,concurrent.futures as cf,json,subprocess,hashlib
base=Path(__file__).resolve().parent
root=base.parents[2]
run=base/(sys.argv[1] if len(sys.argv)>1 else 'run01')
src=root/'1_Code/Python_for_Check'
sys.path[:0]=[str(src/'TenRules_Revision_20260912'),str(src/'Basic_Hypothesis')]
import sim_utils as sim
from scipy.stats import f_oneway
from BF_freeze_20260902 import bf_anova_jzs
audit=pd.read_csv(run/'audit.csv').set_index('g')
def ppc(g):
    rng=np.random.default_rng(42+g)
    loc=run/f'g{g}'
    raw=pd.read_csv(loc/'input.csv')
    assert hashlib.sha256((loc/'input.csv').read_bytes()).hexdigest()==audit.loc[g,'sha256']
    n=raw.subj_idx.nunique()
    with np.load(loc/f'g{g}_refit_chains.npz') as t:
        def load(k):
            return np.column_stack([t[f'{k}.{i}'].reshape(-1) for i in range(n)])
        vs,vo,a,tm,z=map(load,['v_subj(1)','v_subj(0)','a_subj','t_subj','z_subj'])
    assert (z>0).all() and (z<1).all() and vs.shape==(24000,n)
    w=audit.loc[g,'T']+audit.loc[g,'W']
    def stats(d):
        valid=(d.omission==0)&(d.response==1)
        out={}
        for lab,sel in [('all',np.ones(len(d),bool)),('self',d.identity==1),('other',d.identity==0)]:
            q=d[sel];rt=d.rt[valid&sel]*1000
            out[lab+'_om']=q.omission.mean()
            out[lab+'_acc']=q.response.mean()
            out[lab+'_resp_acc']=q.response[q.omission==0].mean()
            out[lab+'_rt']=rt.mean()
            out[lab+'_med']=rt.median()
        u=d[valid].groupby(['subj_idx','identity']).rt.mean().unstack()
        assert len(u)==n and u.notna().all().all()
        out['delta_rt_ms']=1000*(u[0]-u[1]).mean()
        out['delta_acc_pp']=100*(out['self_acc']-out['other_acc'])
        return out
    obs=stats(raw); pred=[]
    for i in rng.choice(len(vs),200,replace=False):
        tp=sim.build_trial_params(vs[i],vo[i],a[i],tm[i],z[i],130)
        m=sim.simulate_trials(tp['v'],tp['a'],tp['t'],tp['z'],w,len(raw),rng)
        pred.append(stats(pd.DataFrame(dict(rt=m['rt'],response=m['response'],omission=m['omission'],identity=tp['identity'],subj_idx=tp['subj_idx']))))
    pred=pd.DataFrame(pred)
    assert np.isfinite(pred.values).all()
    rows=[]
    for k,v in obs.items():
        l,mid,h=pred[k].quantile([.025,.5,.975])
        rows.append(dict(g=g,metric=k,observed=v,median=mid,lo=l,hi=h,inside=l<=v<=h))
    pd.DataFrame(rows).to_csv(loc/'ppc.csv',index=False)
    print('PPC',g,flush=True)
def main():
    image=json.loads((run/'run.json').read_text())['image']
    subprocess.run(['docker','run','--rm','--network=none','-v',run.as_posix()+':/analysis','-v',(base/'diag.py').as_posix()+':/diag.py:ro',image,'python','/diag.py'],check=True)
    diag=pd.read_csv(run/'diagnostics.csv')
    core=pd.read_csv(run/'core.csv')
    old=root/'2_Data/Generate_Data/TenRules_Revision_20260912/refit'
    prev=pd.read_csv(old/'input_conditions_g3g8_refit.csv').set_index('source_group_ids')
    tmp=[]
    for g in audit.index:
        n=int(audit.loc[g,'n'])
        with np.load(run/f'g{g}/g{g}_refit_chains.npz') as t:
            for j in range(n):
                tmp.append(dict(group_id=g,SPE_v=(t[f'v_subj(1).{j}']-t[f'v_subj(0).{j}']).mean()))
    rows=[]
    for label,q in [('historical',pd.read_csv(old/'subject_spe_refit.csv')),('corrected',pd.DataFrame(tmp))]:
        f,p=f_oneway(*[x.SPE_v.values for _,x in q.groupby('group_id')])
        r=bf_anova_jzs(q,.5)
        rows.append(dict(input=label,F=f,p=p,eta2=r['R2'],BF05=r['BF10'],BF1=bf_anova_jzs(q,1)['BF10']))
    print(pd.DataFrame(rows));pd.DataFrame(rows).to_csv(run/'group_test.csv',index=False)
    a=core.query("param=='SPE_v'").set_index('g').copy()
    a['old_stats_spe']=prev.SPE_v
    a['all_pass']=diag.groupby('g').ok.all()
    a.to_csv(run/'contrast.csv')
    print(a.to_string(),flush=True)
    with cf.ProcessPoolExecutor(4) as ex:
        list(ex.map(ppc,range(3,9)))
    q=pd.concat([pd.read_csv(run/f'g{g}/ppc.csv') for g in audit.index])
    q.to_csv(run/'ppc.csv',index=False)
    print(q.groupby('metric').inside.sum())
if __name__=='__main__': main()

