from pathlib import Path
import pandas as pd,numpy as np,json
from scipy import stats
from scipy.special import expit
d=Path(__file__).resolve().parent
r=d.parents[2]/'2_Data/Real_Data/New_Design'
q=r/'_pipeline'
parts=pd.DataFrame(json.loads((q/'stage8_phase_a/participants.json').read_text('utf8')))
main=set(zip(parts.group,parts.subject.astype(int)))
x=pd.concat([pd.read_csv(z) for z in r.glob('Condition*/*.csv')],ignore_index=True).query("stage=='formal'").copy()
x['uid']=list(zip(x.groupID,x.subjectID))
x['sf']=x.Label.eq('self')
x['m']=x.CorrectKey.eq(np.array(list('fjjf'))[(x.subjectID-1)%4])
x['resp']=x.Response.notna()
x['hit']=x.Response.eq(x.CorrectKey)
assert (x.m==((x.Shape==np.where(x.subjectID%2==0,'square','circle'))==x.sf)).all()
assert (x.hit==x.Correct.eq(1)).all() and x.resp.equals(x.RT.notna())
x['w']=(x.W*1000).round();x['t']=(x['T']*1000).round()
assert x.groupby(['uid','w','t','sf','m']).size().eq(12).all()
assert x.uid.nunique()==55 and len(x)==31680
x['early']=x.RT.lt(.2)
x['bad']=(x.stimulus_dur_actual-x['T']).abs()>.0167
for name,data in [('all',x),('main',x[x.uid.isin(main)])]:
 y=data.drop_duplicates('uid')
 print(name,len(y),y.age.describe().round(2).to_dict(),y.gender.value_counts().to_dict(),y.handedness.value_counts().to_dict(),data.early.sum(),data.bad.sum(),(data.early&data.bad).sum())
x['omit']=~x.resp
z=x[x.w==1800].groupby('uid').omit.mean()
print('low omissions',(z<.1).sum(),len(main-set(z[z<.1].index)))
assert x.groupby('uid')[['gender','age','handedness']].nunique().eq(1).all().all()
txt=pd.concat([pd.read_csv(fp,sep='\t') for fp in parts.path]).query("stage=='formal'").copy()
keys=['groupID','subjectID','trialID']
u=x[x.uid.isin(main)].merge(txt,on=keys,validate='1:1',suffixes=('','_txt'))
assert len(u)==16704
for col in ['Label','Shape','CorrectKey','Correct','Response']:
 assert u[col].fillna('-').eq(u[col+'_txt'].fillna('-')).all()
print('max RT discrepancy in ms',1000*(u.RT-u.RT_txt).abs().max())
assert np.allclose(u.RT.round(3),u.RT_txt,equal_nan=True)
assert np.array_equal(u.early,u.RT_txt.lt(.2))
assert np.array_equal(u.bad,(u.stimulus_dur_actual_txt-u.T_txt).abs()>.0167)
x=x[~x.early & ~x.bad]
out=[]
def test(metric,k,arr):
 arr=np.asarray(arr);assert np.isfinite(arr).all()
 t,p=stats.ttest_1samp(arr,0);se=stats.sem(arr);ci=stats.t.ppf(.975,len(arr)-1)*se
 out.append([source,len(arr),metric,k,arr.mean(),arr.mean()-ci,arr.mean()+ci,t,p])
for sel,source in [(main,"CSV"),(main,"TXT"),(set(z[z<.1].index),"CSV"),(set(x.uid),"CSV")]:
 y=x[x.uid.isin(sel)].copy()
 if source=="TXT":y.RT=y.RT.round(3)
 print(len(sel),len(y),y.resp.sum(),y.omit.sum())
 a=y[y.resp]
 for metric,sub,col,func,unit in [('RT',a,'RT','median',-1000),('correct_RT',a[a.hit],'RT','median',-1000),('acc_resp',a,'hit','mean',100),('acc_all',y,'hit','mean',100),('omission',y,'omit','mean',100)]:
    diffs=[]
    for k,b in [('all',sub),('match',sub[sub.m]),('nonmatch',sub[~sub.m])]:
        v=b.groupby(['uid','sf'])[col].agg(func).unstack()
        delta=(v[True]-v[False])*unit
        assert len(delta)==len(sel)
        diffs.append(delta)
        test(metric,k,delta)
    test(metric,'interaction',diffs[1]-diffs[2])
 if len(sel)==29:
    h=a.groupby(['uid','sf','m']).hit.agg(['sum','size'])
    rates=((h['sum']+.5)/(h['size']+1)).unstack()
    hit,fa=[pd.Series(stats.norm.ppf(k),index=rates.index).unstack() for k in (rates[True],1-rates[False])]
    for k,w in [('dprime',hit-fa),('criterion',-.5*(hit+fa))]:test(k,'all',w[True]-w[False])
df=pd.DataFrame(out,columns=['source','n','metric','contrast','diff','lo','hi','t','p'])
print(df.query("source=='TXT' or contrast=='interaction'").round(5).to_string(index=False))
df.to_csv(d/'behavior.csv',index=False)

mt3=json.loads((q/'stage8_phase_a_mt3_continue/continuation_results.json').read_text())
assert mt3['config']['p_between_neutral']
records=[]
for g in range(1,5):
 one=json.loads((q/f'stage8_phase_a/tasks/g{g}_M-T1/stage8_results.json').read_text())['groups'][str(g)]['M-T1']
 three=mt3['groups'][str(g)]
 rho=3*expit(np.asarray(one['fit']['modes'])[:,8])
 records.append([g,len(rho),np.median(rho),sum(rho>2.65),min(one['hyper']['eigval']),one['fit']['n_em_used'],three['fit']['n_em_used_total'],three['converged'],min(three['hyper']['eigval']),min(three['hyper_likelihood_only']['eigval']),three['fit']['history'][-1]['step']])
m=pd.DataFrame(records,columns=['group','n','rho_median','rho_above_2.65','mt1_min_eig','mt1_steps','mt3_steps','mt3_converged','mt3_min_eig','mt3_lik_min_eig','mt3_last_step'])
m.to_csv(d/'model.csv',index=False)
print(m.round(5).to_string(index=False))
assert m['rho_above_2.65'].sum()==27 and m.mt3_converged.sum()==1

