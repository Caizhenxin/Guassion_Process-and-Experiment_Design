from pathlib import Path
import numpy as np,pandas as pd,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib import font_manager as fm
base=Path(__file__).resolve().parent
font=fm.FontProperties(fname='C:/Windows/Fonts/msyh.ttc').get_name()
navy='#17354A';teal='#007B76';orange='#C05225';gray='#526B78'
mpl.rcParams.update({'font.family':font,'font.size':11,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#C2CFD1','axes.titlecolor':navy,'xtick.color':gray,'ytick.color':gray,'text.color':navy,'axes.axisbelow':True})
c=pd.read_csv(base/'curves.csv')
keys=['rt','acc','success','omit']
titles=['反应时优势  /  ms','有效作答的正确率优势  /  百分点','全部练习中的正确反馈率优势  /  百分点','少漏答的优势  /  百分点']
def canvas(title,sub,names):
 fig,axes=plt.subplots(2,2,figsize=(12,7.6))
 fig.subplots_adjust(left=.07,right=.966,bottom=.12,top=.78,wspace=.19,hspace=.48)
 fig.text(.04,.92,title,fontsize=20,weight='bold')
 fig.text(.04,.86,sub,fontsize=11,color=gray)
 fig.legend([Line2D([0],[0],color=col,marker=mark,lw=2) for col,mark in [(teal,'o'),(orange,'s')]],names,ncol=2,frameon=False,loc='upper right',bbox_to_anchor=(.974,.97))
 for ax in axes.flat:
  ax.grid(axis='y',color='#E1E9E9')
  ax.tick_params(length=0,pad=7,labelsize=10)
 return fig,axes.flat
def save(fig,file,note):
 fig.text(.04,.027,note,fontsize=10,color=gray)
 fig.savefig(base/(file+'.png'),dpi=165)
 plt.close(fig)
for name,window,title,sub in [('01_SPE','P120','练习 120 次，自我优势如何变化？','13 人，每段 40 次。正值表示自我占优，竖线为逐人重抽样的 95% 区间。'),('02_early','short_curve','前 32 次练习中的自我优势','练习 32 次和 120 次的两组共 29 人，每段 8 次。竖线为逐人重抽样的 95% 区间。')]:
 fig,axs=canvas(title,sub,['匹配','非匹配'])
 for ax,k,h in zip(axs,keys,titles):
  ax.axhline(0,color='#8A9EA6',lw=1,ls='--')
  ax.set_title(h,loc='left',fontsize=12,pad=10,weight='bold')
  for m,col,marker in [(1,teal,'o'),(0,orange,'s')]:
   q=c[(c.window==window)&(c.M==m)&(c.metric==k)]
   xx=np.arange(len(q));pos=xx+(.034 if m==1 else -.034)
   ax.errorbar(pos,q.estimate,yerr=[q.estimate-q.lo,q.hi-q.estimate],fmt=marker+'-',color=col,capsize=4,lw=2,ms=6,elinewidth=1.15)
  ax.set_xticks(xx,[f'{l}–{r}' for l,r in zip(q.start,q.end)])
  ax.set_xlim(-.33,len(q)-.67);ax.margins(y=.15)
 save(fig,name,'横轴为实际练习试次。反应时和遗漏率用陌生人减自我，正确率及正确反馈率用自我减陌生人。' if window=='P120' else '横轴为实际练习试次。每种配对每段仅 2 次，RT 与正确率只纳入两种身份均有有效响应的人，各点人数见数据表。')
fig,axs=canvas('练习中的自我与陌生人表现','120 次组 13 人，每段 20 次。比较各身份原始水平，正误反应均计入 RT。',['自我','陌生人'])
for ax,k,m in zip(axs,['rt','rt','acc','acc'],[1,0,1,0]):
 q=c[(c.window=='long_curve')&(c.M==m)&(c.metric==k)]
 ax.set_title(('匹配' if m else '非匹配')+('   ·   中位 RT 均值  /  ms' if k=='rt' else '   ·   有效作答正确率  /  %'),fontsize=12,loc='left',pad=10,weight='bold')
 for s,col,mk in [('self',teal,'o'),('stranger',orange,'s')]:
  ax.plot(range(len(q)),q[s],marker=mk,color=col,lw=2)
 ax.set_ylim(*((470,880) if k=='rt' else (30,100)))
 ax.set_xticks(range(6),[f'{l}–{r}' for l,r in zip(q.start,q.end)])
save(fig,'03_levels','横轴为练习试次。每段每种配对 5 次。匹配各点有效人数依次为 11、13、13、13、13、13，非匹配为 13、12、13、13、13、13。')
p=pd.read_csv(base/'oof_local.csv')
fig,axs=canvas('练习表现能预测个人的正式 SPE 吗？','41 人，逐人留出。每点代表一名被试的折外预测，越贴近斜线越准确。',['匹配','非匹配'])
for ax,k,m in zip(axs,['rt','rt','acc','acc'],[1,0,1,0]):
 q=p.query("window=='full' and M==@m and metric==@k and model=='level'")
 unit='ms' if k=='rt' else '百分点'
 ax.set_title(('匹配' if m else '非匹配')+('   ·   RT 优势' if k=='rt' else '   ·   正确率优势')+'  /  '+unit,loc='left',fontsize=12,weight='bold')
 lo,hi=(min(q.observed.min(),q.predicted.min()),max(q.observed.max(),q.predicted.max()))
 ax.plot([lo,hi],[lo,hi],ls='--',color=gray,lw=1)
 ax.scatter(q.observed,q.predicted,s=27,color=teal if m else orange,alpha=.78)
 ax.set_ylabel('预测',color=gray);ax.set_xlim(lo-(hi-lo)*.08,hi+(hi-lo)*.08);ax.set_ylim(ax.get_xlim())
save(fig,'04_predict','横轴为正式实验实测值，纵轴为全部练习预测值。模型仅使用训练折估计参数。')

