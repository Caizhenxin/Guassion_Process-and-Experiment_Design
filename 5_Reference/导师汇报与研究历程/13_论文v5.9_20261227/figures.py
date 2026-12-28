from pathlib import Path
import pandas as pd,numpy as np,sys
d=Path(__file__).resolve().parent
h=d.parent/'11_研究一修正与复算_20261227'
c=d.parent/'12_配置C修正_20261227/run01'
def data(n):return pd.read_csv(next(h.rglob(n+'.csv')))
a=data('表5-1修正')
b=data('表5-2修正')
s=pd.read_csv(d/'scores.csv',index_col=0).sort_values('aggregate')
r=pd.read_csv(d/'folds.csv')
v=pd.read_csv(c/'core.csv')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
blue,green,orange,grey='#245989','#098075','#b05324','#475569'
plt.rcParams.update({'font.family':'Microsoft YaHei','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#9aa9ba','axes.unicode_minus':False,'legend.frameon':False})
def new(n=1,w=7,H=4):return plt.subplots(n,1,figsize=(w,H),layout='constrained')[1]
def save(i):
 for ax in plt.gcf().axes:
  ax.set_axisbelow(True);ax.grid(axis='y',color='#dce5ed',lw=.6)
 plt.savefig(d/f'{i}.png',dpi=310);plt.close()
u=data('匹配逐人差值')
for ax,j,k in zip(new(2,H=6.2),['rt_ms','acc_pp'],['反应时优势（ms）','正确率优势（百分点）']):
 ax.axhline(0,color=grey,ls='--',lw=1)
 for g,part in u.groupby('groupID'):
  y=part[j];ax.scatter(g+np.linspace(-.19,.19,len(y)),y,s=17,color=blue,alpha=.68)
  ax.scatter(g,y.mean(),s=43,color='black',marker='D')
 ax.set(xticks=range(1,9),xticklabels=['G'+str(g) for g in range(1,9)],ylabel=k)
save(333)
for ax,j,k in zip(new(2,H=5.5),[['v(1)','v(0)'],['a']],['漂移率','边界间距']):
 for l,color,lab,offset in zip(j,[blue,green],['自我','陌生人'] if len(j)>1 else ['两身份共用'],[-.09,.09] if len(j)>1 else [0]):
  y=v[v.param==l];m=y['mean'];ax.errorbar(y.g+offset,m,yerr=[m-y.lo,y.hi-m],fmt='o',color=color,label=lab,capsize=4)
 ax.set(xticks=range(3,9),xticklabels=[f'G{g}' for g in range(3,9)],ylabel=k,xlim=(2.5,8.5))
 if len(j)>1:ax.axhline(0,color=grey,ls='--',lw=1)
 ax.legend(ncol=2,loc='upper left')
save(344)
ax=new(H=4)
for off,N,col,l in [(-.18,[3,3,4,3,3,18],blue,'截止计错'),(.18,[3,1,3,3,4,15],green,'删除遗漏')]:
 ax.bar_label(ax.bar(np.arange(6)+off,np.array(N)/18*100,width=.35,color=col,label=l),labels=N,padding=3)
ax.axhline(95,color=orange,ls='--');ax.set(ylim=(0,115),xticks=range(6),xticklabels=['自我 v','陌生人 v','a','t','z','漂移率差'],ylabel='覆盖率（%）');ax.legend(ncol=2,loc='upper left')
save(398)
for i,model in [(458,'M3_Sigmoid'),(461,'M4_SigmoidGP')]:
 for ax,j,k in zip(new(3,H=7.2),['v_self','v_stranger','a'],['自我漂移率','陌生人漂移率','边界间距']):
  z=r[(r.target==j)&(r.model==model)]
  ax.vlines(z.g,z.obs,z.pred,color='#92a3b2')
  ax.scatter(z.g,z.obs,color=blue,label='组层估计');ax.scatter(z.g,z.pred,color=orange,marker='D',label='留出预测')
  ax.set(xticks=range(3,9),xticklabels=[f'G{g}' for g in range(3,9)],ylabel=k,ylim=(.7,1.85) if j=='a' else (-1.4,2.4))
  if j=='v_self':ax.legend(ncol=2,loc='upper left')
 save(i)

ax=new(H=3)
ax.bar_label(ax.barh(['均值','Sigmoid','Sigmoid + GP','线性'],s['aggregate'],color=[blue,green,green,grey]),fmt='%.3f',padding=4)
ax.invert_yaxis();ax.set(xlim=(0,3.95),xlabel='三项 RMSE 的均值（越低越好）');save(469)
ax=new(H=2.85)
ax.bar_label(ax.barh(['正确率（遗漏计错）','仅响应正确率','正确 RT 均值','正确 RT 中位数','遗漏率'],[2,0,2,1,3],color=blue),labels=['2/18','0/18','2/18','1/18','3/18'],padding=5)
ax.invert_yaxis();ax.set(xlim=(0,5),xticks=range(5),xlabel='落入 95% 预测区间的单元数');save(480)
z=data('正式试次').query("groupID>=3 and omission==0").copy()
z['key']=z.Response==z.match_key
print(len(z),z.matched.sum())
ax=new(H=4);lo,hi=z.rt_ms.quantile([.02,.98]);out=[]
for w,color in zip([100,150,200,250],[blue,green,orange,grey]):
 pts=[]
 for left in np.arange(lo,hi-w,w/4):
  part=z[z.rt_ms.between(left,left+w,inclusive='left')];q=part.groupby('Label').key.mean()
  pts.append((left+w/2,100*(q.self-q.stranger)));out.append([w,*pts[-1]])
 ax.plot(*zip(*pts),color=color,label=f'{w} ms')
 print(w,max(pts,key=lambda e:e[1]))
ax.set(xlabel='反应时窗口中心（ms）',ylabel='匹配键选择比例差（百分点）');ax.legend(ncol=2);save(609)
pd.DataFrame(out,columns=['window','center','diff_pp']).to_csv(d/'windows.csv',index=False)
x=data('匹配试次').query("omission==0").copy()
x['bin']=x.groupby('Label').RT.transform(lambda t:pd.qcut(t,5,labels=False)+1)
y=x.groupby(['bin','Label']).Correct.mean().unstack()*100
y['diff']=y.self-y.stranger;print(y);y.to_csv(d/'bins.csv')
ax=new(H=3.55);ax.bar_label(ax.bar(y.index,y['diff'],color=blue,width=.55),fmt='%.1f',padding=4)
ax.set(ylim=(0,32),ylabel='正确率优势（百分点）',xticks=range(1,6),xlabel='各身份内的反应时五等分组（快 → 慢）');save(616)

