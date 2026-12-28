"""Run python -B -X utf8 on this file. Read-only source checks, aggregate outputs here."""
from pathlib import Path
import zipfile,io,subprocess,json,sys
import numpy as np
import pandas as pd
from scipy.stats import f_oneway
out=Path(__file__).resolve().parent
base=out.parents[2]
sys.path.insert(0,str(out.parent/'09_复核依据_20261226'))
import 旧实验输入核对 as old
D,S,C=old.D,old.S,old.C
U=D/'UnExtact'
def export(rows,name):
    df=pd.DataFrame(rows)
    df.to_csv(out/(name+'.csv'),index=False,encoding='utf-8-sig')
    return df
def load(files):
    return pd.concat([pd.read_csv(f) for f in files],ignore_index=True)
def archive(name):
    with zipfile.ZipFile(U/name) as z:
        return load([io.BytesIO(z.read(k)) for k in z.namelist() if '/EXP_data_group' in k])
def git(*args):
    return subprocess.check_output(['git',*args],cwd=base)
def snapshot(commit,g):
    folder='2_Data/Real_Data/HDDM_Ready'
    paths=git('ls-tree','-r','--name-only',commit,folder).decode().splitlines()
    f,=[p for p in paths if f'group{g}_' in p]
    return pd.read_csv(io.BytesIO(git('show',commit+':'+f)))
def key(d):
    # 重复行保留。按原始试次编号排序，比较刺激、实际作答和正确键，忽略组号和时长。
    x=d.sort_values(['stage','trialID'])
    return tuple(zip(x.stage,x.trialID,x.Shape,x.Label,x.CorrectKey,x.Response.fillna('NA'),x.RT.round(8).fillna(-1),x.Correct.fillna(-1)))
def blocks(x):
    return {k:key(d) for k,d in x.groupby(['groupID','subjectID'])}
raw=load(list((U/'raw').glob('EXP_data_group*.csv'))+[D/'Excluded/EXP_data_group2_11.csv'])
emp=load(list((U/'emp_data').glob('EXP_data_group*.csv'))+[D/'Excluded/EXP_data_group2_11.emp_data_copy.csv'])
bak=archive('emp_data_most_raw.zip')
other=archive('data.zip')
rows=[]
for name,x in [('raw88',raw),('emp88',emp),('zip_emp',bak),('zip_data',other)]:
    x=x[x.stage=='formal'].copy()
    m=(x.Shape==np.where(x.subjectID%2==0,'square','circle'))==(x.Label=='self')
    mk=np.array(list('fjjf'))[(x.subjectID.astype(int)-1)%4]
    x['conflict']=m!=(x.CorrectKey==mk)
    x['badpress']=(x.Correct==1)!=(x.Response==x.CorrectKey)
    x['late']=x.RT>x['T']+x.W+.0167
    x['match']=m
    assert (x.Response.isna()==x.RT.isna()).all()
    for (g,t),a in x.groupby(['groupID','T']):
        rows.append(dict(source=name,g=g,T_ms=t*1000,n=a.subjectID.nunique(),trials=len(a),m=a.match.sum(),
                         key_conflict=a.conflict.sum(),bad_correct=a.badpress.sum(),late16_7=a.late.sum()))
export(rows,'四来源按键核验')
origin=blocks(bak)
assert len(origin)==88 and len(set(origin.values()))==88
lookup={v:k for k,v in origin.items()}
sources=[]
for name,x in [('raw88',raw),('emp88',emp),('zip_data',other),('zip_emp',bak)]:
    for (g,s),v in blocks(x).items():
        k=lookup.get(v,(-1,-1))
        source=x[(x.groupID==g)&(x.subjectID==s)]
        target=bak[(bak.groupID==k[0])&(bak.subjectID==k[1])]
        same=all(np.array_equal(np.sort(source[c].values),np.sort(target[c].values)) for c in ['P','T','W'])
        sources.append(dict(source=name,g=g,original_g=k[0],samePTW=same,n=1))
cross=pd.DataFrame(sources).groupby(['source','g','original_g','samePTW'],as_index=False).n.sum()
export(cross,'压缩包与现存记录对照')
print(cross[(cross.g>=7)|(cross.original_g<0)].to_string(index=False))
# 比较按实验规则重建的匹配统计，另重算表5-2。保留每种来源的原编号。
beh=[]
for name,x in [('raw87',raw),('emp87',emp),('zip_emp87',bak)]:
    d=x[(x.stage=='formal')&~((x.groupID==2)&(x.subjectID==11))].copy()
    m=(d.Shape==np.where(d.subjectID%2==0,'square','circle'))==(d.Label=='self')
    assert (m==(d.CorrectKey==np.array(list('fjjf'))[(d.subjectID.astype(int)-1)%4])).all()
    assert ((d.Correct==1)==(d.Response==d.CorrectKey)).all()
    d['acc']=(d.Correct==1).astype(float)
    for scope,w in [('matching',d[m]),('all',d)]:
        for g,a in w.groupby('groupID'):
            assert a.groupby('subjectID').size().eq(260 if scope=='matching' else 520).all()
            ok=(a.Correct==1)&(a.RT>0)
            if scope=='all':ok&=a.RT.between(.15,a['T']+a.W)
            rt=a[ok].groupby(['subjectID','Label']).RT.mean().unstack()
            acc=a.groupby(['subjectID','Label']).acc.mean().unstack()
            diff=1000*(rt.stranger-rt.self)
            assert diff.count()==len(acc)
            beh.append(dict(source=name,scope=scope,g=g,T_ms=a['T'].iloc[0]*1000,n=len(acc),
                 rt_other_self_ms=diff.mean(),se=diff.sem(),acc_self_other_pp=100*(acc.self-acc.stranger).mean(),
                 omission_pct=a.RT.isna().mean()*100))
b=export(beh,'两套分组行为复算')
print(b[(b.g>=7)&(b.source!='emp87')].round(3).to_string(index=False))
# 逐版比较相同记录的作答和遗漏，允许旧版 G7 遗漏填充值不同，单独计数。
def normalized(df):
    x=df.copy()
    x.loc[x.omission==1,'rt']=-1
    return tuple(sorted(zip(x.subj_idx,x.rt.round(8),x.response,x.identity,x.omission)))
history=[]
for g in range(1,9):
    _,ready=old.one(D/'HDDM_Ready',g)
    _,correct=old.one(S/'censored',g)
    for commit in ('164f265','ee02d7e','ee3d324','0fcc3e9','4346b05'):
        a=snapshot(commit,g)
        history.append(dict(g=g,commit=commit,same_fixed=normalized(a)==normalized(ready),
                     same_matched=normalized(a)==normalized(correct),omissions=int(a.omission.sum()),
                     fill_sec=','.join(map(str,sorted(a[a.omission==1].rt.round(4).unique())))))
h=export(history,'Git输入版本')
print(h.groupby('commit')[['same_fixed','same_matched']].sum(),h[h.g==7].to_string(index=False))

# Check historical raw G7 changes and relation of paper estimates to saved fits.
v7=[]
for f in sorted((U/'raw').glob('EXP_data_group7_*.csv')):
    p=f.relative_to(base).as_posix()
    before=pd.read_csv(io.BytesIO(git('show','113d707:'+p)))
    after=pd.read_csv(io.BytesIO(git('show','6581a43:'+p)))
    pd.testing.assert_frame_equal(before.drop(columns='T'),after.drop(columns='T'))
    pd.testing.assert_frame_equal(after,pd.read_csv(f))
    v7.append((before['T']!=after['T']).sum())
print('G7 T changed',sum(v7),sum(x>0 for x in v7))
notebook=next((base/'1_Code/Python_for_Check/Omission').glob('Omission_Sensitivity_Analysis.ipynb'))
cell=json.loads(notebook.read_text(encoding='utf8'))['cells'][12]
log=''.join(cell['outputs'][0]['text'])
assert 'p_outlier=0.0' in ''.join(cell['source']) and 'retry' not in log
sens=pd.read_csv(S/'sensitivity_comparison.csv')
frozen=pd.read_csv(S.parent/'GP_Sigmoid_Frozen6/input_conditions_g3g8.csv').set_index('source_group_ids')
current=pd.read_csv(C/'input_conditions_g3g8_refit.csv').set_index('source_group_ids')
checks=[]
effects={'A':[],'C':[]}
for g in range(1,9):
    _,mat=old.one(S/'censored',g)
    _,fix=old.one(D/'HDDM_Ready',g)
    assert f'遗漏试次: {mat.omission.sum()} (' in log
    for model,folder in [('A',D/'HDDM_Traces'),('B',S/'censor_traces'),('Drop',S/'drop_traces'),('C',C/'fits')]:
        if model=='C' and g<3:continue
        mask=f'g{g}_refit_' if model=='C' else f'*group{g}_*'
        statsfile,=folder.glob(mask+'stats.csv')
        t=pd.read_csv(statsfile,index_col=0)
        chainfile,=folder.glob(mask+'*.npz')
        if model=='C':
            meta=json.loads((folder/f'g{g}_refit_meta.json').read_text(encoding='utf8'))
            assert meta['data'].endswith(old.one(D/'HDDM_Ready',g)[0].relative_to(base).as_posix())
            assert meta['p_outlier']==0
        with np.load(chainfile) as ch:
            diffs=[]
            for k,col in [('v(1)','v_self'),('v(0)','v_stranger'),('a','a'),('t','t')]:
                if model=='A' and g<3:continue
                if model in ('A','C'):
                    dest=(frozen if model=='A' else current).loc[g,col+'_mean']
                else:
                    r=sens[(sens.group_id==g)&(sens.parameter==col)]
                    dest=r['censor_mean' if model=='B' else 'drop_mean'].iloc[0]
                diffs.append(abs(t.loc[k,'mean']-dest))
            row=dict(group=g,model=model,max_abs_delta=max(diffs,default=np.nan),
                     mean_v_self=t.loc['v(1)','mean'],mean_v_other=t.loc['v(0)','mean'])
            for name,frame in [('fixed',fix),('matched',mat)]:
                mins=frame.groupby('subj_idx').rt.min()
                row[name+'_all_t0_ge_rtmin']=sum(np.all(ch[f't_subj.{i}']>=v) for i,v in mins.items())
            checks.append(row)
            if g>=3 and model in effects:
                def value(s):
                    return ch[s].mean() if model=='C' else t.loc[s,'mean']
                effects[model].append([value(f'v_subj(1).{i}')-value(f'v_subj(0).{i}') for i in range(mat.subj_idx.nunique())])
print(export(checks,'拟合与下游参数核对').groupby('model').agg({'max_abs_delta':'max','fixed_all_t0_ge_rtmin':'sum','matched_all_t0_ge_rtmin':'sum'}))
for model,arr in effects.items():print(model,f_oneway(*arr))

# 仅供溯源对照，按候选备份统计图9-3与9-5分母，后者按身份分箱。
extras=[]
for name,x in [('raw88',raw),('raw87',raw),('emp87',emp),('zip_emp87',bak)]:
    a=x[x.stage=='formal'].copy()
    if name!='raw88': a=a[~((a.groupID==2)&(a.subjectID==11))].copy()
    a=a.sort_values(['groupID','subjectID','trialID'])
    a['matched']=(a.Shape==np.where(a.subjectID%2==0,'square','circle'))==(a.Label=='self')
    a['acc']=(a.Correct==1).astype(int)
    six=a[(a.groupID>=3)&a.RT.notna()]
    w=a[a.matched&a.RT.notna()]
    props=[]
    for label in ('self','stranger'):
        y=w[w.Label==label]
        props.append(y.groupby(pd.qcut(y.RT.rank(method='first'),5,labels=False)).acc.mean().values)
    r=dict(source=name,six_responded=len(six),six_match=int(six.matched.sum()),six_nonmatch=int((~six.matched).sum()),all_match_responded=len(w))
    r.update({f'bin{i+1}_pp':v for i,v in enumerate(100*(props[0]-props[1]))})
    extras.append(r)
print(export(extras,'研究五分母及分箱对照').round(3).to_string(index=False))

