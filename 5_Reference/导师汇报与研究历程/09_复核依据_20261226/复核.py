"""v5.8 审阅附带复核。只读原数据、原模型与保存链，独立导出汇总。"""
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy import stats

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[2]
PACKAGE = 'TenRules_Revision_20260912'
GEN = BASE/'2_Data/Generate_Data'/PACKAGE
REAL = BASE/'2_Data/Real_Data'
OLD = BASE/'5_Reference/05_交付件/图表审阅_v563/92_v57进度/03_配置C预测复核.csv'
sys.path.insert(0, str(BASE/'1_Code/Python_for_Check'/PACKAGE))
import sim_utils as sim

def save(df, name):
    df.to_csv(OUT/name, index=False, encoding='utf-8-sig')

def recovery():
    df = pd.read_csv(GEN/'param_recovery_refit/recovery_by_job.csv')
    df = df[(df.kind=='condition') & df.group_id.between(3,8)]
    assert len(df)==36 and df.tag.nunique()==36
    rows = []
    for r in df.itertuples():
        # 原运行脚本将实际链写在 param_recovery 下，逐次验明对应关系。
        root = GEN/'param_recovery/fits'/r.scheme
        meta = json.loads((root/f'{r.tag}_meta.json').read_text(encoding='utf8'))
        assert meta['n_trials']==r.n_trials and meta['p_outlier']==(0 if r.scheme=='censor' else .05)
        with np.load(root/f'{r.tag}_traces.npz') as z:
            s, o = z['v(1)'], z['v(0)']
        assert s.shape==o.shape==(2500,)
        err = max(abs(s.mean()-r.v_self_est),abs(o.mean()-r.v_stranger_est),
                  abs((s-o).mean()-r.SPE_v_est))
        assert err<1e-10
        assert abs(r.SPE_v_lo-(r.v_self_lo-r.v_stranger_hi))<1e-10
        assert abs(r.SPE_v_hi-(r.v_self_hi-r.v_stranger_lo))<1e-10
        lo, hi = np.quantile(s-o,[.025,.975])
        rows.append(dict(tag=r.tag,scheme=r.scheme,group_id=r.group_id,rep=r.rep,
                         max_mean_delta=err,truth=r.SPE_v_true,estimate=r.SPE_v_est,
                         old_lo=r.SPE_v_lo,old_hi=r.SPE_v_hi,old_hit=int(r.SPE_v_covered),
                         paired_lo=lo,paired_hi=hi,paired_hit=int(lo<=r.SPE_v_true<=hi)))
    out = pd.DataFrame(rows)
    save(out,'研究二_逐次差值区间.csv')
    print(out.groupby('scheme')[['old_hit','paired_hit']].sum(),flush=True)

def ppc(use_cdf):
    # 与 refit_downstream_update.run_ppc_refit 相同的选链和试次模拟方法。
    # 仅在旧分支复现对自然尺度 z_subj 的正态 CDF 变换。
    rng = np.random.default_rng(42)
    truth = sim.load_frozen_truth().set_index('group_id')
    metrics = ['acc_all','acc_responded','omission_rate','correct_rt_mean_ms','correct_rt_q50_ms']
    rows, zcheck = [], []
    for g in range(3,9):
        path = GEN/'refit/fits'/f'g{g}_refit_chains.npz'
        with np.load(path) as chain:
            ids = sorted(int(k.split('.')[-1]) for k in chain.files if k.startswith('v_subj(1).'))
            assert not any(k.startswith('z_subj_trans.') for k in chain.files)
            def stack(key):
                return np.column_stack([chain[f'{key}.{i}'].reshape(-1) for i in ids])
            v1,v0,a,t,z = map(stack,['v_subj(1)','v_subj(0)','a_subj','t_subj','z_subj'])
        assert 0<z.min() and z.max()<1 and z.shape==(24000,len(ids))
        zcheck.append(dict(group_id=g,n_subjects=len(ids),min_z=z.min(),max_z=z.max(),
                           mean_z=z.mean(),mean_cdf_z=ndtr(z).mean()))
        if use_cdf:
            z=ndtr(z)
        selection = rng.choice(len(v1),size=200,replace=False)
        deadline = float((truth.loc[g,'T_ms']+truth.loc[g,'W_ms'])/1000)
        rawfile, = (REAL/'HDDM_Ready').glob(f'hddm_data_group{g}_*.csv')
        raw = pd.read_csv(rawfile)
        assert len(raw)==len(ids)*260
        def cells(frame):
            return {'all':sim.behavior_stats(frame),
                    'self':sim.behavior_stats(frame[frame.identity==1]),
                    'stranger':sim.behavior_stats(frame[frame.identity==0])}
        obs=cells(raw)
        pred=[]
        for d in selection:
            tp=sim.build_trial_params(v1[d],v0[d],a[d],t[d],z[d],sim.TRIALS_PER_IDENTITY)
            v=sim.simulate_trials(tp['v'],tp['a'],tp['t'],tp['z'],deadline,len(tp['v']),rng)
            frame=pd.DataFrame({k:v[k] for k in ['rt','response','omission']})
            frame['identity']=tp['identity']
            pred.append(cells(frame))
        for label,values in obs.items():
            for stat in metrics:
                x=values[stat]
                lo,med,hi=np.percentile([q[label][stat] for q in pred],[2.5,50,97.5])
                assert np.isfinite([x,lo,med,hi]).all()
                rows.append([g,label,stat,x,med,lo,hi,int(lo<=x<=hi)])
        print('原转换' if use_cdf else '直接使用起点比例',g,flush=True)
    res=pd.DataFrame(rows,columns=['group_id','identity','stat','observed','pred_median',
                                   'pred_lo95','pred_hi95','inside95'])
    assert len(res)==90
    if use_cdf:
        keys=['group_id','identity','stat']
        def sorted_values(frame):
            return frame.set_index(keys).sort_index()
        old=sorted_values(pd.read_csv(OLD))
        new=sorted_values(res)
        assert old.index.equals(new.index)
        print('复现原表最大误差',np.max(np.abs((old-new).values)),flush=True)
        np.testing.assert_allclose(new.values,old.values,atol=1e-9,rtol=0)
        save(pd.DataFrame(zcheck),'研究三_起点尺度.csv')
    save(res,'研究三_PPC原转换.csv' if use_cdf else '研究三_PPC直接使用起点比例.csv')
    print(res.groupby('stat').inside95.sum(),flush=True)

def interaction():
    df=pd.DataFrame(json.loads((REAL/'New_Design/_pipeline/v54_29/spe_interaction_29.json').read_text(encoding='utf8')))
    assert len(df)==29
    rows=[]
    for metric,scale in [('rt',1000),('acc',-100)]:
        m=(df['om_'+metric]-df['sm_'+metric])*scale
        n=(df['on_'+metric]-df['sn_'+metric])*scale
        for category,v in [('match',m),('nonmatch',n),('interaction',m-n)]:
            test=stats.ttest_1samp(v,0)
            lo,hi=test.confidence_interval()
            rows.append([metric,category,len(v),v.mean(),lo,hi,test.statistic,test.pvalue])
    save(pd.DataFrame(rows,columns=['metric','contrast','n','estimate','lo95','hi95','t','p_raw']),
         '研究四_行为交互.csv')

if __name__=='__main__':
    recovery()
    interaction()
    ppc(True)
    ppc(False)
