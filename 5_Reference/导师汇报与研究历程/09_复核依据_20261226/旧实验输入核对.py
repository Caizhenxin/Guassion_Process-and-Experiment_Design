"""核对旧实验的试次集合与图 9-5 的观测点。只导出汇总，不改变旧文件。"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import stats

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[2]
D=ROOT/'2_Data/Real_Data'
S=ROOT/'2_Data/Generate_Data/Omission_Sensitivity'
C=ROOT/'2_Data/Generate_Data/TenRules_Revision_20260912/refit'

def signature(x):
    # 不依赖文件顺序或组内被试编号。重复试次保留，RT 以秒计。
    return tuple(sorted(zip(x.rt.round(8),x.omission,x.response,x.identity)))

def one(folder,group):
    path,=folder.glob(f'hddm_data_group{group}_*.csv')
    return path,pd.read_csv(path)

def classify(trials,lookup):
    return {k:lookup[signature(df)] for k,df in trials.groupby('subj_idx')}

def check():
    summaries=[]
    raw_groups=[]
    pools={k:[] for k in ['HDDM_Ready','matching_88','matching_87']}
    for g in range(1,9):
        files=sorted((D/'UnExtact/raw').glob(f'EXP_data_group{g}_*.csv'))
        excluded=list((D/'Excluded').glob(f'EXP_data_group{g}_11.csv'))
        assert len(excluded)==int(g==2)
        raw=pd.concat([pd.read_csv(f).assign(excluded=f in excluded) for f in files+excluded])
        raw=raw[raw.stage=='formal'].copy()
        # experiment_formal_newcon.m L79-94、L869-903，另外用 CorrectKey 交叉核对。
        selfshape=np.where(raw.subjectID%2==0,'square','circle')
        raw['matched']=(raw.Shape==selfshape)==(raw.Label=='self')
        keys=np.array(list('fjjf'))[(raw.subjectID.astype(int)-1)%4]
        disagree=(raw.CorrectKey==keys)!=raw.matched
        assert not disagree[~raw.excluded].any()
        raw['omission']=raw.RT.isna().astype(int)
        raw['rt']=raw.RT.fillna(raw['T']+raw.W)
        raw['response']=(raw.Correct==1).astype(int)
        raw['identity']=(raw.Label=='self').astype(int)
        raw_groups.append(raw)
        lookup={}
        for k,x in raw.groupby(['subjectID','matched']):
            assert len(x)==260 and signature(x) not in lookup
            lookup[signature(x)]=k
        path,a=one(D/'HDDM_Ready',g)
        _,b=one(S/'censored',g)
        _,drop=one(S/'drop_omission',g)
        pd.testing.assert_frame_equal(b[b.omission==0].drop(columns='omission').reset_index(drop=True),
                                      drop.reset_index(drop=True),check_dtype=False,check_like=True)
        ca,cb=classify(a,lookup),classify(b,lookup)
        assert len(ca)==len(cb)==len(files)+len(excluded)
        assert len(set(k for k,m in ca.values()))==len(ca)
        assert len(set(k for k,m in cb.values()))==len(cb)
        assert all(m for k,m in cb.values())
        assert all(bool(m)==(k%2==1) for k,m in ca.values())
        assert {k:v[0] for k,v in ca.items()}=={k:v[0] for k,v in cb.items()}
        mc=sum(int(m) for k,m in ca.values())
        info=dict(group=g,records=len(ca),ready_matching=mc,ready_nonmatching=len(ca)-mc,
                  censor_matching=len(cb),omitted_ready=int(a.omission.sum()),
                  omitted_censor=int(b.omission.sum()),excluded_key_conflicts=int(disagree.sum()))
        if g>=3:
            meta=json.loads((C/'fits'/f'g{g}_refit_meta.json').read_text(encoding='utf8'))
            assert meta['data'].endswith(path.relative_to(ROOT).as_posix())
            assert meta['n_trials']==len(a) and meta['n_subjects']==len(ca) and meta['p_outlier']==0
            with np.load(C/'fits'/f'g{g}_refit_chains.npz') as chain:
                for lab,df in [('ready',a),('matching',b)]:
                    mins=df.groupby('subj_idx').rt.min()
                    probs=[np.mean(chain[f't_subj.{i}']>=v) for i,v in mins.items()]
                    info[lab+'_t0_all_outside']=sum(v==1 for v in probs)
        summaries.append(info)
        pools['HDDM_Ready'].append(a)
        pools['matching_88'].append(b)
        pools['matching_87'].append(raw[raw.matched & ~raw.excluded])
    result=pd.DataFrame(summaries)
    print(result.to_string(index=False))
    result.to_csv(OUT/'旧实验_逐组来源核对.csv',index=False,encoding='utf-8-sig')
    bins=[]
    for label,frames in pools.items():
        all_rows=pd.concat(frames,ignore_index=True)
        observed=all_rows[all_rows.omission==0].copy()
        props=[]
        for id_ in [1,0]:
            r=observed[observed.identity==id_]
            index=pd.qcut(r.rt.rank(method='first'),5,labels=False)
            props.append(r.groupby(index).response.mean().to_numpy())
        delta=(props[0]-props[1])*100
        print(label,len(observed),delta.round(3))
        if label=='HDDM_Ready':
            source=ROOT/'5_Reference/05_交付件/图表审阅_v563/92_v57进度/04_分位复核.csv'
            np.testing.assert_allclose(np.ravel(props),pd.read_csv(source).p_matching)
        for i,x in enumerate(delta):
            bins.append(dict(input=label,responded=len(observed),bin=i+1,
                             acc_self=props[0][i],acc_other=props[1][i],delta_pp=x))
    pd.DataFrame(bins).to_csv(OUT/'图9-5_观测分箱核对.csv',index=False,encoding='utf-8-sig')
    return pd.concat(raw_groups,ignore_index=True)

def behavior(raw):
    # 对齐旧版表 5-1，负值表示自我快。另按表 5-2 的相反符号独立重算。
    old=pd.read_csv(D/'EXP_data_combined.csv',low_memory=False)
    old=old[old.stage=='formal'].copy()
    key=['groupID','subjectID','trialID']
    a=raw.sort_values(key).reset_index(drop=True)
    b=old.sort_values(key).reset_index(drop=True)
    assert not a.duplicated(key).any()
    pd.testing.assert_frame_equal(a[key+['Shape','Label','CorrectKey','Correct']],
                                  b[key+['Shape','Label','CorrectKey','Correct']],check_dtype=False)
    np.testing.assert_allclose(a.RT,b.RT,equal_nan=True)
    assert ((a.Label=='self')==(b.Identity=='Self')).all()
    fixed=(a.Shape=='circle')==(a.Label=='self')
    assert ((b.Matching=='Matching')==fixed).all()
    print(pd.crosstab(fixed,a.matched))
    print('重合记录核对')
    counts=[]
    for f in (D/'UnExtact/raw').glob('EXP_data_group8_*.csv'):
        left=pd.read_csv(f).drop(columns=['groupID','T'])
        right=pd.read_csv(f.with_name(f.name.replace('group8_','group7_'))).drop(columns=['groupID','T'])
        assert left.equals(right) and left.shape[1]==14
        counts.append(len(left))
    print(len(counts),sum(counts))
    records=[]
    tests=[]
    for source,mask in [('legacy_flag_88',fixed),('matching_88',a.matched),
                        ('matching_87',a.matched & ~a.excluded),('table5_2_all_87',~a.excluded)]:
        d=a[mask]
        correct=(d.Correct==1)&(d.RT>0)
        if source=='table5_2_all_87':
            correct&=d.RT.between(.15,d['T']+d.W)
        by=['groupID','subjectID','Label']
        rt=d[correct].groupby(by).RT.mean().unstack()
        acc=d.groupby(by).response.mean().unstack()
        out=pd.DataFrame({'self_minus_other_rt_ms':(rt['self']-rt.stranger)*1000,
                          'self_minus_other_acc_pp':(acc['self']-acc.stranger)*100})
        assert out.notna().all().all() and len(out)==d.groupby(['groupID','subjectID']).ngroups
        for g,group in out.groupby(level=0):
            x=d[d.groupID==g]
            records.append(dict(scope=source,group=g,records=len(group),trials=len(x),
                                omission_pct=100*x.omission.mean(),not_correct_pct=100*(1-x.response.mean()),
                                self_minus_other_rt_ms=group.self_minus_other_rt_ms.mean(),
                                other_minus_self_rt_ms=-group.self_minus_other_rt_ms.mean(),
                                self_minus_other_acc_pp=group.self_minus_other_acc_pp.mean()))
        if source=='table5_2_all_87':
            continue
        for col in out:
            for start in [1,3]:
                groups=[x[col].to_numpy() for g,x in out.groupby(level=0) if g>=start]
                f,p=stats.f_oneway(*groups)
                tests.append(dict(scope=source,metric=col,groups=f'G{start}-G8',
                                  df1=len(groups)-1,df2=sum(map(len,groups))-len(groups),F=f,
                                  nominal_p_only=p))
    summary=pd.DataFrame(records)
    print(summary.pivot(index='group',columns='scope',values='self_minus_other_rt_ms').round(3))
    save=pd.DataFrame(tests)
    print(save.round(5).to_string(index=False))
    summary.to_csv(OUT/'研究一_各组行为口径.csv',index=False,encoding='utf-8-sig')
    save.to_csv(OUT/'研究一_历史检验敏感性_非独立.csv',index=False,encoding='utf-8-sig')

if __name__=='__main__':
    behavior(check())
