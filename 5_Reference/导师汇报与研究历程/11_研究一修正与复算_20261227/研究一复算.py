from pathlib import Path
import sys, zipfile, hashlib, io, re
import pandas as pd
import numpy as np
from scipy import stats
import docx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here=Path(__file__).resolve().parent
D=here.parents[2]/'2_Data/Real_Data'
out=here/(sys.argv[1] if len(sys.argv)>1 else '结果')
assert out.parent==here and out.name not in ('.','..')
out.mkdir(exist_ok=False)
priv=out/'本地数据'
priv.mkdir()
def save(x,n,private=False):
    x.to_csv((priv if private else out)/(n+'.csv'),index=False,encoding='utf-8-sig')
def sha(b):return hashlib.sha256(b).hexdigest()
U=D/'UnExtact'
files=sorted((U/'emp_data').glob('EXP_data_group*.csv'))
assert len(files)==87
frames=[];audit=[];seen=set()
with zipfile.ZipFile(U/'emp_data_most_raw.zip') as z:
    for file in files:
        b=file.read_bytes()
        a=pd.read_csv(io.BytesIO(b))
        archived=pd.read_csv(io.BytesIO(z.read('emp_data/'+file.name)))
        cols=['groupID','subjectID','stage','trialID','P','T','W','Shape','Label','CorrectKey','Response','RT','Correct']
        pd.testing.assert_frame_equal(a[cols],archived[cols],check_dtype=False,atol=1e-8,rtol=0)
        g,i=map(int,re.findall(r'\d+',file.stem))
        assert (a.groupID==g).all() and (a.subjectID==i).all() and (g,i)!=(2,11)
        sig=sha(a[cols[2:4]+cols[7:]].round(8).to_csv(index=False).encode())
        assert sig not in seen
        seen.add(sig)
        group={8:7,9:8}.get(g,g)
        uid=f'G{group}_{i:03d}'
        audit.append(dict(file=file.name,source_group=g,group=group,uid=uid,sha256=sha(b),P=a.P.iloc[0],practice=(a.stage=='practice').sum(),formal=(a.stage=='formal').sum()))
        frames.append(a[cols].assign(source_group=g,groupID=group,uid=uid))
df=pd.concat(frames,ignore_index=True)
assert not df.duplicated(['uid','stage','trialID']).any()
df['match_key']=np.array(list('fjjf'))[(df.subjectID.astype(int)-1)%4]
df['matched']=(df.Shape==np.where(df.subjectID%2==0,'square','circle'))==(df.Label=='self')
df['omission']=df.Response.isna().astype(int)
df['rt_ms']=df.RT*1000
df['correct_key_check']=(df.CorrectKey==df.match_key)==df.matched
df['correct_check']=(df.Response==df.CorrectKey)==(df.Correct==1)
assert df.RT.isna().equals(df.Response.isna())
formal=df[df.stage=='formal'].copy()
assert formal.correct_key_check.all() and formal.correct_check.all()
assert len(formal)==45240 and formal.groupby(['uid','matched','Label']).size().eq(130).all()
assert formal.groupby('groupID').uid.nunique().tolist()==[11,11,10,11,11,10,12,11]
print('QC',df.groupby('stage')[['correct_key_check','correct_check']].sum(),len(seen))
save(pd.DataFrame(audit),'来源映射',True)
save(df,'全试次',True)
save(formal,'正式试次',True)
save(formal[formal.matched],'匹配试次',True)
v58=pd.read_csv(D/'EXP_data_combined.csv',low_memory=False)
v58['uid']=v58.SubjectUID
v58['matched']=v58.Matching=='Matching'
v58['rt_ms']=v58.RT*1000
v58['omission']=v58.RT.isna().astype(int)
legacy=v58.copy()
correct=v58.copy()
correct['matched']=(correct.Shape==np.where(correct.subjectID%2==0,'square','circle'))==(correct.Label=='self')
raw87=correct[~((correct.groupID==2)&(correct.subjectID==11))]
def group_stats(x,scope):
    q=x[x.matched].copy() if scope=='match' else x.copy()
    valid=(q.Correct==1)&(q.rt_ms>0)
    if scope=='all':valid &= q.RT.between(.15,q['T']+q.W)
    ix=['groupID','uid','Label']
    rt=q[valid].groupby(ix).rt_ms.mean().unstack()
    ac=q.groupby(ix).Correct.mean().unstack()
    u=pd.DataFrame({'rt_ms':rt.stranger-rt.self,'acc_pp':100*(ac.self-ac.stranger)})
    assert u.notna().all().all() and len(u)==q.uid.nunique()
    a=q.groupby('groupID').agg(n=('uid','nunique'),trials=('uid','size'),omitted=('omission','sum'),accuracy=('Correct','mean'),P=('P','first'),T=('T','first'),W=('W','first'))
    a['omission_pct']=100*a.omitted/a.trials
    a['not_correct_pct']=100*(1-a.accuracy)
    for k in u:
        z=u[k].groupby(level=0)
        a[k]=z.mean()
        a[k+'_se']=z.sem()
        h=stats.t.ppf(.975,a.n-1)*z.sem()
        a[k+'_lo']=a[k]-h
        a[k+'_hi']=a[k]+h
    return a,u
def tests(u,step):
    for low in [1,3]:
        for metric in u:
            groups=[v.values for g,v in u[metric].groupby(level=0) if g>=low]
            n=np.array(list(map(len,groups)));k=len(n)
            means=np.array([v.mean() for v in groups]);allx=np.concatenate(groups)
            f,p=stats.f_oneway(*groups)
            eta=sum(n*(means-allx.mean())**2)/sum((allx-allx.mean())**2)
            w=n/np.array([v.var(ddof=1) for v in groups])
            c=sum((1-w/w.sum())**2/(n-1))/(k*k-1)
            fw=sum(w*(means-np.average(means,weights=w))**2)/(k-1)/(1+2*(k-2)*c)
            yield dict(step=step,first_group=low,metric=metric,N=n.sum(),df1=k-1,df2=n.sum()-k,F=f,p=p,eta2=eta,Welch_F=fw,Welch_df2=1/(3*c),Welch_p=stats.f.sf(fw,k-1,1/(3*c)))
results=[];stages=[]
for step,x in [('v58',legacy),('recoded88',correct),('recoded87',raw87),('final87',formal)]:
    a,u=group_stats(x,'match')
    stages.append(a.reset_index().assign(step=step))
    results.extend(tests(u,step))
    if step=='final87':save(u.reset_index(),'匹配逐人差值',True)
steps=pd.concat(stages)
save(steps,'分步匹配复算')
ts=pd.DataFrame(results)
save(ts,'组间检验')
print(ts[ts.step.isin(['v58','final87'])].round(6).to_string(index=False))
assert np.allclose(ts.F[:3],[2.792,1.489,3.096],atol=.00051)
oldall,_=group_stats(raw87,'all')
newall,ua=group_stats(formal,'all')
save(ua.reset_index(),'全正式逐人差值',True)
save(newall.reset_index(),'表5-2修正')
print(newall[['rt_ms','rt_ms_se','omission_pct','not_correct_pct']].round(3))
table=a.copy()
table['self_minus_other_ms']=-a.rt_ms
table['self_minus_other_acc']=a.acc_pp/100
save(table.reset_index(),'表5-1修正')
print(a[['rt_ms','rt_ms_se','acc_pp','acc_pp_se','omission_pct']].round(3))
doc=docx.Document(next((here.parents[1]/'05_交付件').glob('*v5.8*.docx')))
comp=[]
for j,scope,now in [(13,'match',a),(14,'all',newall)]:
    for r in doc.tables[j].rows[1:]:
        x=[c.text.replace('−','-').replace('≈','') for c in r.cells]
        g=int(x[0][1]);q=now.loc[g]
        rt=-float(x[3]) if j==13 else float(x[2].split('（')[0])
        om=float(x[2] if j==13 else x[4].strip('%'))
        prev=stages[0].set_index('groupID').loc[g] if j==13 else oldall.loc[g]
        assert abs(prev.rt_ms-rt)<(.0051 if j==13 else .051)
        comp.append(dict(scope=scope,g=g,old_rt_ms=rt,new_rt_ms=q.rt_ms,change_ms=q.rt_ms-rt,
          old_om_pct=om,new_om_pct=q.omission_pct,old_acc_pp=float(x[4])*100 if j==13 else np.nan,
          new_acc_pp=q.acc_pp if j==13 else np.nan))
cmp=pd.DataFrame(comp)
save(cmp,'与v58逐组对照')
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':11})
fig,ax=plt.subplots(1,2,figsize=(11,5.6))
for pane,k,title in zip(ax,['rt_ms','acc_pp'],['反应时优势（毫秒）','正确率优势（百分点）']):
    last=stages[0].set_index('groupID')[k]
    for g in a.index:
        y=u.loc[g,k].to_numpy()
        pane.scatter(g+np.linspace(-.15,.15,len(y)),np.sort(y),s=11,color='#abc6d0',alpha=.72,label='修正后个人差值' if g==1 else None)
    pane.axhline(0,c='#939fa9',lw=.8,ls='--')
    pane.scatter(last.index-.18,last,marker='x',color='#b3531d',s=48,label='v5.8 均值')
    pane.errorbar(a.index+.13,a[k],yerr=a[k+'_hi']-a[k],fmt='D',ms=5,capsize=3,color='#075a71',label='修正均值及 95% 区间')
    pane.set_xticks(range(1,9),[f'G{i}' for i in range(1,9)])
    pane.set_title(title);pane.spines[['top','right']].set_visible(False)
fig.suptitle('匹配试次中的自我优势   |   旧版与修正结果',fontsize=16)
fig.legend(*ax[0].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(.5,.055))
fig.text(.5,.025,'正值表示自我优势。RT 取正确反应，正确率将遗漏计错。区间按组内个人差值计算。',ha='center',fontsize=10)
fig.tight_layout(rect=[0,.14,1,.94])
fig.savefig(out/'图5-1对照.png',dpi=240)

