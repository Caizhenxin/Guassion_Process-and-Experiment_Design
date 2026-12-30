from pathlib import Path
import pandas as pd,numpy as np,base64
from PIL import Image
base=Path(__file__).resolve().parent
def read(name):return pd.read_csv(base/(name+'.csv'))
d=read('change');p=read('prediction');a=read('audit');v=read('oof_local')
assert a.query("stage=='practice'").trials.sum()==2168 and a.query("stage=='formal'").clean.sum()==31140
assert read('feedback').query('sample=="all" and M==-1').transitions.sum()==2004
for key,g in v.groupby(['window','M','metric','model']):
 w,m,k,r=key
 line=p.query("window==@w and M==@m and metric==@k and model==@r").iloc[0]
 assert g.local_index.nunique()==len(g)==line.n
 for col,rm in [('predicted',line.rmse),('group_mean',line.group_rmse)]:
  assert abs(np.sqrt(((g[col]-g.observed)**2).mean())-rm)<1e-6
assert p.holm8.count()==8 and d.holm24.count()==24
body=['''<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>练习中的自我优势 | 研究一</title>
<style>body{margin:auto;max-width:1010px;padding:4vw;color:#1a3545;font:17px/1.8 "Microsoft YaHei",sans-serif}h1{font-size:clamp(24px,4vw,42px);line-height:1.3}h2{margin-top:46px;border-top:2px solid #1a3545;padding-top:22px;font-size:24px}h3{font-size:19px}small,summary{color:#4f6874}b,a{color:#006d68}a{margin-right:14px}summary{cursor:pointer}aside{background:#eaf5f3;border-left:4px solid #007b76;padding:17px 22px}table{border-collapse:collapse;width:100%;font-size:15px;white-space:nowrap;text-align:right;font-variant-numeric:tabular-nums}div{overflow:auto}td,th{padding:7px 10px;border-bottom:1px solid #d6e2e5}th{background:#eef3f5}td:first-child,th:first-child{text-align:left}img{width:100%;display:block;margin:24px 0}details{margin:16px 0}p{margin:15px 0}@media print{body{font-size:12px}img,table{break-inside:avoid}h2,h3{break-after:avoid}}</style>
<small>自我联结形成与表达　/　研究一　　第二批实验　·　探索性分析</small>
<h1>随着练习增加，匹配判断中的自我优势会扩大吗？</h1>
<aside>练习期间最清楚的变化是漏答减少。匹配试次中，自我标签的速度和正确率优势在早段已经出现。现有记录没有稳定显示这一优势随练习扩大，也不足以根据练习成绩准确预测个人在正式实验中的优势。</aside>
<p><a href="#early">前 32 次</a><a href="#long">完整 120 次</a><a href="#feedback">反馈与后续反应</a><a href="#pred">预测正式 SPE</a><a href="#method">方法与复核</a></p>
<p>55 人均先学习配对规则 60 秒。14 人没有额外练习，只用于正式阶段描述。其余 41 人贡献 2,168 条记录。练习中刺激约 83.3 ms，截止约 1,200 ms。每连续 4 次恰好包含四种配对各一次。下文的“自我”按文字标签定义，非匹配时图形联结身份相反。</p>
<div><table><tr><th>练习次数</th><th>人数</th><th>试次</th><th>正确</th><th>错误</th><th>过快</th><th>过慢</th><th>清洗后有效作答</th></tr>
<tr><td>8</td><td>12</td><td>96</td><td>41</td><td>20</td><td>0</td><td>35</td><td>61</td></tr><tr><td>32</td><td>16</td><td>512</td><td>266</td><td>132</td><td>0</td><td>114</td><td>395</td></tr><tr><td>120</td><td>13</td><td>1,560</td><td>1,050</td><td>333</td><td>10</td><td>167</td><td>1,366</td></tr></table></div>
<p><b>分母决定我们在问什么。</b>“正确反馈率”按全部试次统计，过慢、过快都没有获得正确反馈。“正确率”只看有效作答。RT 先在每个人、每种配对内部取中位数，包括有效错误反应，再按人算差值并等权平均。正值一律表示自我占优。</p>''']
def add(s):body.append(s)
def pic(name):
 path=base/(name+'.png')
 with Image.open(path) as im:im.verify()
 add('<img alt="'+name+'" src="data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()+'">')
def table(head,rows):
 add('<div><table><tr>'+''.join('<th>'+s+'</th>' for s in head.split())+'</tr>')
 for row in rows:add('<tr>'+''.join('<td>'+str(k)+'</td>' for k in row)+'</tr>')
 add('</table></div>')
metric={'rt':'RT（ms）','crt':'正确反应 RT','acc':'正确率','success':'正确反馈率','omit':'少漏答'}
cond=['非匹配','匹配','匹配减非匹配']
def delta(w):
 q=d[(d.window==w)&d.metric.isin(['rt','acc','success','omit'])].sort_values(['M','metric'])
 table('判断 指标 配对人数 首段 末段 末减首 95%区间 校正p',[[cond[r.M],metric[r.metric],r.n,*[f'{s:.1f}' for s in [r.first,r.last,r.estimate]],f'[{r.lo:.1f}, {r.hi:.1f}]',f'{r.holm24:.3f}'] for r in q.itertuples()])
add('''<h2 id="early">01　最初 32 次，首先改善的是按时作答</h2>
<p>练习 32 次和 120 次的两组共 29 人。这 29 人由练习量确定，和毕业论文筛选出的 29 人不是同一名单。比较同一批人的前 16 次与后 16 次，遗漏率从 34.7% 降至 12.7%，正确反馈率从 40.3% 升至 63.4%。有效作答正确率从 62.3% 升至 69.7%，变化区间为 −3.6 至 +16.9 个百分点。已作答的中位 RT 均值从 660 到 734 ms。随着漏答减少，较慢的反应也可能被记录下来。</p>''')
pic('02_early')
add('''<p>匹配 RT 优势在两段均为正。非匹配正确率差从自我较低趋近零，区间很宽。按 8 次画图时，四段匹配有效人数为 18、26、25、28，非匹配为 14、23、27、25。图中相邻点可能来自不同人，因此检验采用更宽的时间段并只比较两段都有数据的人。</p>
<details><summary>查看前 16 次与后 16 次的配对变化</summary>''')
delta('common32')
add('''</details><h2 id="long">02　练习到 120 次，匹配优势始终可见</h2>
<p>以下只追踪同一组 13 人。前、中、后三段各有 40 次，每人每种配对 10 次。总体遗漏率依次为 21.7%、5.4%、5.0%。正确反馈率为 54.8%、75.2%、71.9%。</p>''')
pic('01_SPE')
add('''<p><b>匹配。</b>自我正确反馈率从 63.1% 升至 85.4%，陌生人从 49.2% 升至 61.5%。两者之差扩大 10.0 个百分点。但有效作答中的正确率优势只增加 1.25 个百分点，少漏答优势从 0 增至 6.15 个百分点。两种分母的差异提示，不能直接把正确反馈优势的增长归因于联结学习率。</p>
<p><b>非匹配。</b>正确反馈优势从 +6.9 到 −3.8 个百分点，RT 优势从 −33.6 到 +11.0 ms。两种指标变化方向不同，均不足以确认优势反转。</p>
<p><b>两类判断的差异。</b>匹配减非匹配的正确反馈优势首末变化为 +20.77 个百分点。未校正百分位区间为 [1.54, 41.54]，配对 t 检验原始 p 约 .07。小样本下两种推断不完全一致，24 项比较校正后未通过。对应有效作答正确率差的变化为 +8.23 个百分点，区间 [−17.48, 35.58]。不能据此断言匹配与非匹配的学习速度不同。</p>''')
delta('P120')
add('''<p>只取正确反应时，匹配 RT 优势仍从 109.4 到 125.4 ms，变化区间 [−62.6, 99.2] ms。作为分段以外的检查，按每种配对第几次出现的 log₂ 值拟合个人趋势。120 次组匹配正确反馈优势每翻倍增加 2.7 个百分点，区间 [−4.1, 9.7]。这些趋势不能唯一识别联结形成速度。</p>''')
pic('03_levels')
add('''<h2 id="feedback">03　看到错误反馈，下次相同配对是否改善？</h2>
<p>追踪同一人的下一次相同图形与标签组合，间隔 1 至 7 次，得到 2,004 个相邻转移。首次出现无上次反馈。下表按转移次数汇总，长练习组权重较高。</p>''')
table('上次反馈 人数 转移数 下次正确反馈率 下次遗漏率 下次有效正确率 下次RT中位数',[[{'error':'错误','ok':'正确','slow':'过慢','fast':'过快'}[r.previous],r.n,r.transitions,*[f'{j:.1f}%' for j in [r.next_success,r.next_omit,r.next_acc]],f'{r.next_medianRT:.0f} ms'] for r in read('feedback').query('sample=="all" and M==-1').itertuples()])
add('''<p>同一人同一配对内对比，错误后与正确后下次获得正确反馈的概率差为 +3.2 个百分点（29 人，区间 −1.9 至 8.3）。直接汇总与配对结果方向不同，提示人的差异、不同配对的难度和练习次数影响了结果。</p>
<p>为检查相邻顺序是否提供额外信息，在同一人、同一配对、同一阶段内打乱反馈顺序 4,900 次，只比较阶段内相邻出现。120 次组错误后相对正确后的差为 −25.8 个百分点，打乱顺序也有 −25.6 个百分点。32 次组为 −22.9 与 −21.6。没有可靠证据表明一次错误反馈带来额外改进。120 次组过慢后再次漏答的差为 +30.2 个百分点，打乱后平均 +18.5，提示遗漏可能成串出现。反馈由行为决定，没有随机无反馈对照，不能解释为反馈的因果作用。</p>
<h2 id="pred">04　用练习表现预测正式阶段的个人差异</h2>
<p>41 人进入预测，每次留下 1 人，只用另外 40 人建立关系。正式阶段匹配平均 ΔRT 为 56.04 ms、ΔACC 为 8.85 个百分点，非匹配分别为 11.25 ms、−0.60 个百分点。群体差异清楚，并不意味着能准确预测每个人。</p>
<p>各行均为留一被试的均方根误差（RMSE），越低越好。两个均值基线分别使用训练集全体和同练习量组。练习模型在组均值上加入练习阶段同种判断的四项自我优势。下表最后一列比较完整练习模型与组均值，校正覆盖前 8 次及完整练习两套预测。</p>''')
def forecast():
 for m in [1,0]:
  for k in ['rt','acc']:
   q=p[(p.M==m)&(p.metric==k)]
   def line(w,r='level'):return q[(q.window==w)&(q.model==r)].iloc[0]
   z=line('full')
   yield [cond[m],metric[k],*[f'{s:.2f}' for s in [z.grand_rmse,z.group_rmse,line('first8').rmse,z.rmse,line('full','growth').rmse]],f'{z.holm8:.3f}']
table('判断 指标 全体均值 组均值 前8次 全部练习 加入前后变化 校正p',forecast())
pic('04_predict')
add('''<p>完整练习对匹配 ΔRT 有一点预测信号。练习与正式的同指标相关为 r = .34（38 人）。相对组均值，RMSE 降低 1.43 ms，但平均绝对误差从 34.09 升至 35.03 ms，且不优于全体均值。仅预测正确反应 RT 时，误差从 65.52 到 66.16 ms。单独看 120 次组，匹配 RT 误差从 57.60 降至 50.71 ms，但只有 13 人，且仅 6 人误差减小，需独立验证。</p>
<p>前 8 次每种配对只有两条记录，41 人中仅 28 人能算出匹配 RT 和正确率差，非匹配仅 24 人。完整练习两类各 38 人。练习匹配 ΔRT 的奇偶次相关为 .34（32 人），正式为 .28（41 人）。差值的不稳定性可能限制预测，相关本身不能作为精确的预测上限。</p>
<h2 id="method">05　方法、边界与后续建模</h2>
<p>所有反馈按程序重建。先判未作答，再判小于 150 ms 的过快，余下按对错分类。2,168 条全部进入反馈与遗漏分析。RT 与作答正确率剔除小于 200 ms 的 30 条、刺激时长偏差超过 16.7 ms 的 4 条，重叠 1 条。保留 2,135 条，其中 1,822 条有效响应。正式阶段同规则清洗后 55 人共 31,140 条，预测用其中有练习的 41 人、23,160 条。未使用第一批数据。</p>
<p>不确定性用 5,000 次按人有放回抽样的百分位区间。首末段在个人内部做差。两个观察窗口 × 四项指标 × 三种对比共 24 项双侧配对 t 检验使用 Holm 校正。区间为逐项未校正区间。时间段及模型属于探索性选择，短窗和长窗有重叠，不能视为独立复现。</p>
<p>预测使用固定惩罚的岭回归，训练集内按练习量组去均值并标准化，缺失用训练折中位数填补，整列缺失时令其不起作用。练习组内打乱正式结果 4,999 次，与观察值一起计算单侧改善概率。未针对测试结果选参数。正式阶段合并所有时长，W 与区块顺序重合，练习与正式条件有差异。群体均值是对照，模型没有使用被试的正式试次作输入。</p>
<aside>下一步的机制模拟应同时重现三件事：早段已有匹配优势，遗漏在前段快速减少，非匹配差值较不稳定。所有人都经历过 60 秒学习，现有记录没有覆盖联结从零开始的过程。初始联结、反馈学习、提取与判断偏向仍需依靠模型恢复检验能否区分。</aside>
<p><small>研究一基于真实行为，不含认知 ANN 拟合。数据表、复跑脚本和校验结果保存在同目录。</small></p></html>''')
(base/'研究一_练习与正式SPE.html').write_text(''.join(body),encoding='utf8')
print('Verified all 36 out-of-fold summaries and 4 figures.')
