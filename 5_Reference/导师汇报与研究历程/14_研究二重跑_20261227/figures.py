import numpy as np,pandas as pd,sys,os,json
from pathlib import Path
base=Path(__file__).resolve().parent
root=base.parents[2]
d=base/sys.argv[1]
src=root/'2_Data/Generate_Data/Omission_Sensitivity'
a=pd.read_csv(d/'audit.csv')
x=pd.read_csv(d/'comparison.csv')
q=pd.read_csv(d/'diagnostic_summary.csv')
diag=pd.read_csv(d/'diagnostics.csv')
def sub(k):return x[x.param==k].set_index('g').sort_index()
v=sub('v_self');o=sub('v_stranger');s=sub('SPE_v')
assert len(x)==48 and len(q)==16

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'Microsoft YaHei','axes.unicode_minus':False,'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False})
blue,green,orange,grey='#245989','#098075','#b05324','#475569'
def new(n,H):return plt.subplots(n,1,figsize=(7,H),layout='constrained')[1]
def save(i):
 for ax in plt.gcf().axes:
  ax.set_axisbelow(True);ax.grid(axis='y',color='#dce5ed',lw=.6)
 plt.savefig(d/f'{i}.png',dpi=310);plt.close()
ticks=np.arange(1,9)
for ax,m,label in zip(new(2,6.9),[v,s],['自我漂移率的变化','身份差值的变化']):
 ax.axhline(0,color=grey,ls='--',lw=1)
 for g,row in m.iterrows():
  X,Y=row.new_om_pct,row.delta
  ax.scatter(X,Y,s=48,marker='o' if row.both_ok else 'x',color=blue if row.both_ok else orange)
  ax.annotate(f'G{g}',(X,Y),xytext=(5 if g not in (3,6) else -6,6 if g not in (3,5) else -14),ha='left' if g not in (3,6) else 'right',textcoords='offset points')
 ax.set_ylabel(label);ax.set_xlim(0,80);ax.margins(y=.22)
ax.set_xlabel('遗漏率（%）')
save(377)
axes=new(2,6.1)
for mode,ofs,color,lab in [('censor',-.12,blue,'截止计错'),('drop',.12,green,'删除遗漏')]:
 z=q.query('method==@mode').sort_values('g')
 axes[0].scatter(z.g+ofs,z.maxR,color=color,label=lab)
 axes[1].scatter(z.g+ofs,z[['minB','minT']].min(axis=1),color=color)
for ax,y,label in zip(axes,[1.01,400],['最大 R-hat','最小 ESS']):
 ax.set(xticks=ticks,xticklabels=['G'+str(i) for i in ticks],ylabel=label,xlim=(.5,8.5))
 ax.axhline(y,color=orange,ls='--',lw=1)
 ax.margins(y=.18)
axes[0].legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,1.25))
save(409)
for ax,m,label in zip(new(3,7.3),[v,o,s],['自我漂移率','陌生人漂移率','漂移率身份差']):
 for mode,ofs,color,lab in [('censor',-.12,blue,'截止计错'),('drop',.12,green,'删除遗漏')]:
  y=m[mode+'_mean'];ax.errorbar(ticks+ofs,y,yerr=[y-m[mode+'_lo'],m[mode+'_hi']-y],fmt='o',ms=4,color=color,label=lab,capsize=3)
 ax.set(xticks=ticks,xticklabels=['G'+str(i) for i in ticks],ylabel=label,xlim=(.5,8.5))
 ax.axhline(0,color=grey,ls='--',lw=1)
 if m is v:ax.legend(ncol=2,loc='upper center',bbox_to_anchor=(.5,1.35))
save(412)

