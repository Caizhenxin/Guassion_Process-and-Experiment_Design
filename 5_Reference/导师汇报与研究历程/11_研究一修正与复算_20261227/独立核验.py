from pathlib import Path
import numpy as np,pandas as pd
from scipy import stats
import sys
root=Path(__file__).resolve().parent/(sys.argv[1] if len(sys.argv)>1 else '结果')
priv=root/'本地数据'
d=pd.read_csv(priv/'正式试次.csv')
meta=pd.read_csv(priv/'来源映射.csv')
assert len(d)==45240 and d.matched.sum()==22620 and d.uid.nunique()==87
key=d.CorrectKey==d.match_key
assert key.equals(d.matched)
# 从实际按键重算，按文件为单位
r=d.loc[key].copy()
r['hit']=r.Response==r.CorrectKey
r['value']=r.RT.where(r.hit&(r.RT>0))*1000
w=r.groupby(['uid','groupID','Label'])[['hit','value']].mean().unstack()
u=pd.DataFrame(dict(rt_ms=w['value'].stranger-w['value'].self,acc_pp=100*(w.hit.self-w.hit.stranger))).reset_index()
prev=pd.read_csv(priv/'匹配逐人差值.csv').sort_values('uid')
np.testing.assert_allclose(u.sort_values('uid')[['rt_ms','acc_pp']],prev[['rt_ms','acc_pp']],atol=1e-9)
rows=[]
for name,s in [('all',u),('without_G7_G8',u[u.groupID<=6]),('practice_logged',u[~u.uid.isin(meta.loc[meta.practice!=meta.P,'uid'])]),('G3_G8',u[u.groupID>=3])]:
 for metric in ['rt_ms','acc_pp']:
    gr=[v.to_numpy() for _,v in s.groupby('groupID')[metric]]
    f,p=stats.f_oneway(*gr)
    ss=sum(((v-v.mean())**2).sum() for v in gr)
    eta=1-ss/((s[metric]-s[metric].mean())**2).sum()
    rows.append(dict(subset=name,metric=metric,n=len(s),df1=len(gr)-1,df2=len(s)-len(gr),F=f,p=p,eta2=eta))
v=pd.DataFrame(rows)
print(v.round(7).to_string(index=False))
v.to_csv(root/'补充敏感性.csv',encoding='utf-8-sig',index=False)
print(u[~u.uid.isin(meta.loc[meta.practice!=meta.P,'uid'])].query('groupID==5')[['rt_ms','acc_pp']].mean())

