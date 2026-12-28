import pandas as pd,numpy as np
from pathlib import Path
def read(name):return pd.read_csv(name+'.csv')
d,f,s,c,b=map(read,['metrics','folds','seed_scores','cells','intervals'])
assert len(d)==40 and len(f)==512 and len(c)==3840 and len(s)==50
assert not d.iloc[:,:9].isna().any().any()
for n,N in [(55,31140),(29,16537)]:
 assert f[f.n==n].groupby(['task','model']).trials.sum().eq(N).all()
 for key,cols in [('dRT',['true_dRT','pred_dRT']),('dACC',['true_dACC','pred_dACC'])]:
  err=(c[cols[0]]-c[cols[1]])**2
  ids=['n','task','model']
  assert np.allclose(err.groupby([c[k] for k in ids]).mean().sort_index()**.5,d.set_index(ids)[key].sort_index())
out=['''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>第二批实验 · ANN 预测检验</title><style>
body{margin:0;background:#f6f6f1;color:#182e3a;font:16px/1.75 "Microsoft YaHei",sans-serif}main{max-width:1080px;margin:auto;padding:4vw}h1{font-size:clamp(25px,4vw,42px);line-height:1.35}h2{padding-top:24px;border-top:2px solid #213f52;margin-top:44px}h3{margin:26px 0 6px}a,b,summary{color:#086861}a{margin-right:14px}summary{cursor:pointer}div{overflow:auto}table{border-collapse:collapse;width:100%;white-space:nowrap;background:white;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px;border-bottom:1px solid #d9e1e1}th{font-size:14px;background:#e7edec}td:first-child,th:first-child{text-align:left}.best{color:#006253;background:#d6efe7;font-weight:bold}aside{background:#163749;color:white;padding:20px 24px}section{display:flex;flex-wrap:wrap}svg{max-width:100%;flex:1 1 340px}small{color:#485e69}details{margin-top:15px}</style><main>
<small>实验设计空间研究　 /　阶段一　 /　第二批实验</small>
<h1>ANN 能预测多少自我优势？</h1>
<aside>55 人留一设计组合时，ANN 对遗漏率的预测最好，GP 对已作答的反应时和正确率预测最好。换成自我与陌生人的差值，ANN 相对分层均值的误差只变化了 +0.25 ms 和 −0.28 个百分点，两项配对区间都跨零。现有结果不足以据此推荐最优设计。</aside>
<p><a href="#a55">55 人主比较</a><a href="#a29">29 人敏感性分析</a><a href="#methods">方法与复核</a></p>
<p>每折拿走一个完整的练习量 × 刺激时长 × 反应窗组合，保留另外 47 个组合训练。汇总 48 次预测，按标签与匹配性拆为 192 格，再配成 96 个自我优势。这里检验已知水平的新组合，训练中仍可见同一人在其他组合的表现。</p>
<small>误差越低越好，绿色标出各列最小值，不代表显著差异。RT、ΔRT、W1 均为毫秒，比例误差为百分点。NLL 为每试次离散联合负对数似然，W1 为响应时分布的分箱 Wasserstein 距离，其余主表指标为 RMSE。</small>''']
cols='model NLL Omit RT ACC W1_ms dRT dACC'.split()
labels=dict(model='模型',Omit='遗漏率',ACC='正确率',RT='中位 RT',W1_ms='W1',dRT='ΔRT',dACC='ΔACC',holdout='留出值',metric='指标',estimate='误差差值',low='下界',high='上界',matchRT='匹配 ΔRT',nonRT='非匹配 ΔRT',matchACC='匹配 ΔACC',nonACC='非匹配 ΔACC')
def table(z,fields=cols,best=True):
 out.append('<div><table><tr>'+''.join('<th>'+labels.get(k,k)+'</th>' for k in fields)+'</tr>')
 for _,r in z.iterrows():
  out.append('<tr>')
  for k in fields:
   x=r[k];v=str(x) if isinstance(x,str) or k=='holdout' else (f'{x:.4f}' if k=='NLL' else f'{x:.2f}')
   tag=' class="best"' if best and k!='model' and x==z[k].min() else ''
   out.append('<td'+tag+'>'+v+'</td>')
  out.append('</tr>')
 out.append('</table></div>')
def plot(z,mm):
 a=z[z.match==mm]
 l=min(-60,np.floor(a[['true_dRT','pred_dRT']].min().min()/40)*40);u=max(120,np.ceil(a[['true_dRT','pred_dRT']].max().max()/40)*40)
 X=lambda x:60+300*(x-l)/(u-l)
 Y=lambda x:350-300*(x-l)/(u-l)
 out.append(f'<svg viewBox="0 0 410 410"><text x="60" y="25">{"匹配" if mm else "非匹配"}　ρ = {a.true_dRT.corr(a.pred_dRT,method="spearman"):.2f}</text>')
 for x in np.arange(l,u+1,40):
  out.append(f'<path stroke="#d4dcdc" d="M60 {Y(x)}h300 M{X(x)} 50v300"/><g font-size="12" text-anchor="middle"><text x="{X(x)}" y="370">{x:g}</text><text x="40" y="{Y(x)+4}">{x:g}</text></g>')
 out.append('<path stroke="#708293" stroke-dasharray="4 4" d="M60 350L360 50"/><text x="145" y="396">实测 ΔRT (ms)</text><text transform="translate(14 260) rotate(-90)">预测 ΔRT (ms)</text>')
 for r in a.itertuples():
  out.append(f'<circle cx="{X(r.true_dRT)}" cy="{Y(r.pred_dRT)}" r="4.8" fill="{("#b85b22","#007a73")[mm]}" opacity=".73"><title>P {r.P} / T {r.T} / W {r.W}　实测 {r.true_dRT:.1f}　预测 {r.pred_dRT:.1f}</title></circle>')
 out.append('</svg>')
for n in [55,29]:
 z=d[d.n==n];h=z[z.task=='design']
 out.append(f'<h2 id="a{n}">{n} 人 · '+('全部采集样本' if n==55 else '论文入选样本')+'</h2>')
 table(h)
 out.append('<h3>ANN 相对分层均值的差异</h3><p>负数表示 ANN 误差较低。按练习组在组内重抽被试 1,000 次，给出 95% 百分位区间。固定已训练模型，区间不包含重新训练或另选设计点的不确定性。</p>')
 table(b.query('n==@n and task=="design" and type=="ANN-minus" and model=="Mean" and metric in ["dRT","dACC"]'),['metric','estimate','low','high'],False)
 out.append('<h3>哪些条件的自我优势更大？</h3><p>每点代表一个留出组合，虚线表示预测与实测完全一致。ρ 衡量排序。悬停查看组合。非匹配预测集中在狭窄范围内，未能稳定排出自我优势的大小。</p><section>')
 for mm in [1,0]:plot(c.query('n==@n and task=="design" and model=="ANN"'),mm)
 out.append('</section>')
 table(h,'model matchRT nonRT matchACC nonACC'.split())
 out.append('<details><summary>展开五个独立 ANN 的表现</summary>')
 table(s.query('n==@n and task=="design"'),[k for k in cols if k!='W1_ms'],False)
 out.append('</details><h3>换一种留出方式</h3>')
 for k,name in [('P','练习量 · 4 折'),('T','刺激时长 · 4 折'),('W','反应窗 · 3 折'),('person','被试 · 5 折，合并折外预测')]:
  out.append('<p>'+name+'</p>');table(z[z.task==k])
 out.append('<p>留被试时，先合并各折的预测与观测再评估，会抵消部分组间误差。以下另列每折分别计分后取算术平均的结果，反映小组预测的波动。没有响应的格子不计算条件正确率和 RT。</p>')
 table(f.query('n==@n and task=="person"').groupby('model').mean(numeric_only=True).reset_index(),[k for k in cols if k!='W1_ms'])
 out.append('<p>ANN 分窗口结果。1800 ms 一折的训练记录最多到 1200 ms，后续时间箱没有训练信息。窗口与区块顺序完全重合，不能据此分离窗口、疲劳和练习效应。</p>')
 table(f.query('n==@n and task=="W" and model=="ANN"'),['holdout','Omit','RT','ACC','dRT','dACC'],False)
out.append('''<h2 id="methods">方法与复核</h2><p>55 人保留 31,140 条，29 人保留 16,537 条。排除 RT 小于 200 ms 或实际刺激时长偏差超过 16.7 ms 的试次。保留遗漏和有效错误反应。29 人由旧名单固定，其中包含按最长窗口遗漏率筛选的因素，属于嵌套敏感性分析。</p>
<p>按条件汇集试次，RT 取已响应中位数，正确率按已响应计算。ΔRT 为陌生人减自我，ΔACC 为自我减陌生人。该口径与论文逐人计算后平均的结果不可直接比较。表中 ANN 是五个初始化的概率平均值，其他模型为单次确定性拟合。GP 是直接预测行为的核分类模型，未比较原论文的参数映射或 DDM。</p>
<p><a href="README.md">复跑与模型细节</a><a href="metrics.csv">全部指标</a><a href="cells.csv">逐条件结果</a><a href="folds.csv">逐折结果</a><a href="intervals.csv">区间</a><a href="seed_scores.csv">随机种子</a></p></main></html>''')
Path('报告.html').write_text(''.join(out),encoding='utf8')
print('Verified coverage and SPE errors for 40 comparisons')
