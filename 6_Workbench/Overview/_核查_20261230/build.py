# -*- coding: utf-8 -*-
"""从冻结的旧页和本地表生成单文件总览。项目根目录下运行。"""
from pathlib import Path
import re,csv,hashlib,html
from urllib.parse import quote
w=Path('6_Workbench/Overview')
backup=w/'index_v5.6_20261230_1033.bak.html'
assert hashlib.sha256(backup.read_bytes()).hexdigest().startswith('5f1f9d78d01c9d19')
h=backup.read_text('utf-8-sig')
b=Path('5_Reference/导师汇报与研究历程')
dirs={x.name[:2]:x for x in b.glob('[0-9][0-9]_*') if x.is_dir()}
src={'paper':next(Path('5_Reference/05_交付件').glob('毕业*v5.13*.docx')),'pdf':next(Path('5_Reference/05_交付件').glob('*v5.13*.pdf')),'core':Path('1_Code/DDM_Core'),'exp':Path('1_Code/Experiment'),'old':Path('1_Code/Python_for_Check/TenRules_Revision_20260912'),'out':Path('2_Data/Generate_Data/TenRules_Revision_20260912'),'reports':Path('4_Reports'),**dirs}
def loc(x):
 k,_,s=x.partition('/')
 return src[k]/s if s else src[k]
def link(x):
 label,x=x.split('|')
 if x.startswith('#'):url=x
 else:
  f=loc(x)
  assert f.is_file(),f
  url='../../'+quote(f.as_posix(),safe='/._-')
 return '<a href="'+url+'"'+('' if x.startswith('#') else ' target="_blank" rel="noopener" title="'+html.escape(f.as_posix())+'"')+'>'+label+'</a>'
def links(*items):return '<div class="refs">'+''.join(map(link,items))+'</div>'
def data(x):
 with loc(x).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def table(header,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+s+'</th>' for s in header.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(s)+'</td>' for s in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def sec(id,s):return f'<h3 id="{id}" class="sec">{s}</h3>'
def hero(k,title,note):return f'<div class="hero"><div class="k">{k}</div><h2>{title}</h2><p class="note">{note}</p></div>'
def card(title,body,*refs):return '<article class="card"><h4>'+title+'</h4><p>'+body+'</p>'+links(*refs)+'</article>'
def pair(*cards):return '<div class="duo">'+''.join(cards)+'</div>'
def call(t):return '<p class="cue">'+t+'</p>'
from docx import Document
from docx.oxml.ns import qn
doc=Document(src['paper'])
figdir=w/'figures_v513'
figdir.mkdir(exist_ok=True)
def fig(i,n,note):
 pp=doc.paragraphs
 assert pp[i+1].text.startswith('图'+n+' ')
 part=doc.part.related_parts[pp[i]._p.xpath('.//a:blip')[0].get(qn('r:embed'))]
 assert part.content_type=='image/png'
 name='figures_v513/'+n+'.png'
 (w/name).write_bytes(part.blob)
 return f'<figure class="proof"><a href="{name}" target="_blank" rel="noopener"><img alt="{pp[i+1].text}" loading="lazy" src="{name}"></a><figcaption><b>图 {n}　</b>{note} <a href="{name}" target="_blank" rel="noopener">查看原图 ↗</a></figcaption></figure>'
css="""<style>
html{scroll-padding-top:16px}
.proof{margin:8px 0;min-width:0;max-width:100%;border-radius:10px;border:1px solid var(--line);overflow:hidden;background:var(--panel)}
.proof img{display:block;width:100%;height:clamp(180px,22vw,305px);object-fit:contain;background:#fff}
.proof figcaption{padding:12px 15px;font-size:15px}.proof b{color:var(--part)}
.proof>a:focus-visible{display:block;outline-offset:-3px}
.now{font-size:16px;line-height:1.72;overflow-wrap:anywhere}
.now h4{font-size:19px;margin:0 0 8px}
.now h2{max-width:34em;text-wrap:balance}
.now .hero{margin-bottom:16px}
.now .hero p{margin:10px 0 0}
.now .k,.now strong,.route small{color:var(--part)}
.now .card{min-width:0;padding:18px 20px}
.duo{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin:14px 0}
.now .refs{display:flex;flex-wrap:wrap;gap:7px;margin:12px 0}
.refs a,.refs button{color:var(--part);border:1px solid var(--line);font:inherit;font-size:14px;line-height:1.55;background:var(--panel);border-radius:7px;padding:5px 11px;text-decoration:none;cursor:pointer}
.refs a:hover,.refs button:hover,.route a:hover,.node:hover{border-color:var(--part);background:var(--panel2)}
a:focus-visible,button:focus-visible,summary:focus-visible,.tabs label:focus-visible{outline:2px solid var(--part);outline-offset:3px}
.cue{padding:13px 17px;border-left:3px solid var(--warn);background:var(--panel2);margin:16px 0}
.route{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:12px;margin:16px 0}
.route a{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px;color:var(--text);text-decoration:none;position:relative}
.route a:not(:last-child):after{content:'→';position:absolute;right:-15px;top:43%;color:var(--part);background:var(--bg);line-height:1;z-index:1}
.route b,.route small,.route span{display:block}
.route small{font-size:14px}.route b{font-size:19px;margin:7px 0}.route span{color:var(--muted);font-size:15px}
.now .scroll,.archive{overflow:auto;max-width:100%}
.now table{min-width:720px;table-layout:auto;font-size:15px}
.now td,.now th{padding:10px 12px;line-height:1.6;word-break:normal}
.now th{white-space:nowrap;background:var(--panel2)}.now td:first-child{font-weight:600;min-width:90px}
.now td.win{background:color-mix(in srgb,var(--ok) 14%,var(--panel));font-weight:bold}
.now .score{display:block;height:4px;background:var(--part);margin:5px 0}
.now .mini{font-size:14px;color:var(--muted)}
.mapbox{padding:18px;border:1px solid var(--line);border-radius:15px;background:var(--panel);margin:14px 0}
.flow{display:grid;grid-template-columns:1fr 1fr;column-gap:20px;text-align:center}
.node{display:block;color:var(--text);text-decoration:none;background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px;line-height:1.5}
.node span{display:block;color:var(--muted);font-size:14px;margin-top:3px}
.flow .full{grid-column:1/-1}.node b{color:var(--part);margin-right:9px}.sim b{color:var(--pending)}.real b{color:var(--ok)}
.flow .arrow{color:var(--muted);font-size:14px;line-height:1.4;padding:6px 0}
.flow svg{width:100%;height:29px;display:block;color:var(--part)}
.flow .back{border:1px dashed var(--warn);color:var(--warn);border-radius:8px;text-decoration:none;padding:7px;margin:10px 0 0;font-size:14px}
.mapbox:fullscreen{overflow:auto;background:var(--bg);padding:18px 6vw;border:none}
.flow .node:focus,.now :target{outline:2px solid var(--part);outline-offset:2px}
.archive{border-top:1px dashed var(--line);margin:34px 0 0;padding:15px 2px}
.archive>summary{cursor:pointer;color:var(--warn);font-weight:600;padding:8px}
.archive .oldcontent{padding:14px 3px}
.now .tag{font-size:14px;display:inline-block;margin-right:8px;color:var(--ok)}
.now .tag.late{color:var(--pending)}.now .tag.check{color:var(--warn)}
@media(max-width:900px){.route{grid-template-columns:1fr 1fr}.route a:not(:last-child):after{display:none}.duo{grid-template-columns:1fr}}
@media(max-width:650px){.wrap{padding:14px 12px}.top h1{font-size:22px}.tabs{gap:0;display:grid;grid-template-columns:repeat(3,1fr)}.tabs label{padding:9px 1px;font-size:clamp(11px,3.3vw,14px);text-align:center}.now .hero{padding:15px}.now .hero h2{font-size:22px}.route{gap:7px}.route a{padding:11px}.route a:last-child{grid-column:1/-1}.route b{font-size:16px}.mapbox{padding:9px}.flow{column-gap:7px}.node{font-size:15px;padding:9px 5px}.node span,.flow .arrow{font-size:13px}.now .card{padding:15px}.now .sec{font-size:20px}.archive .oldcontent{min-width:720px}}
</style>"""
route=[('观察范围','八组历史记录','哪些反应来得及被记录？'),('遗漏处理','两种编码 × 八组','估计目标变了，方法排序会变吗？'),('设计预测','六组留一条件','设计变量能预测决策参数吗？'),('机制约束','新实验 · 29 人','更会辨别，还是更容易选匹配？'),('跨研究定位','70 个对比','换一套统计规则，优势还一样大吗？')]
a=hero('01　研究主线　／　自我优势效应的实验设计空间与参数可识别性','为什么同一个人，在不同判断中表现出不同的自我优势？','先看哪些反应能被记录，再看如何估计、预测和解释。自我优势 SPE 用两项指标衡量。速度看陌生人减自我的反应时，准确性看自我减陌生人的正确率。正值均表示自我占优。')
a+=links('完整建模流程 ↓|#workflow','比较与实现 →|#compare','数字与图表 →|#p3','Word · v5.13|paper','PDF · 88 页|pdf','本版修订说明|20/修订说明.md')
a+='<div class="route">'+''.join(f'<a href="#r{i}"><small>研究{j} · {x}</small><b>{y}</b><span>{z}</span></a>' for i,(j,(x,y,z)) in enumerate(zip('一二三四五',route),1))+'</div>'
a+=call('<b>关键转折</b>　研究二和三都从研究一出发。研究三沿用研究二截止计错的参数表。如果想用预测选择实验条件，还要说清希望测到的优势是什么。研究四用新实验比较确认和拒绝，研究五用同一批人改变统计规则。')
a+=pair(card('固定算法，改变判断类型','<strong>35.3 ms</strong>　已响应试次中，匹配判断的速度优势比非匹配更大。该事后对比限制了机制解释，尚不能分摊两条通道的贡献。','表 8-2 · 同一人内比较|#r4'),card('固定被试，改变试次范围','<strong>4.4 → 9.5 个百分点</strong>　只保留匹配作答后，正确率优势从低于参照中位数变为高于它。这是同一样本的重算。','表 9-2 · 分步重算|#r5'))
a+=sec('workflow','完整建模流程　｜　从理论假设到可解释的参数')
def node(n,title,note,dest,c='full'):return f'<a class="node {c}" href="#{dest}"><b>{n}</b>{title}<span>{note}</span></a>'
def down(t,c='full'):return f'<div class="arrow {c}">↓　{t}</div>'
def fork(rev=False):
 path='M25 0V10H75V0M50 10V25M49 20L50 25L51 20' if rev else 'M50 0V10M25 25V10H75V25M24 20L25 25L26 20M74 20L75 25L76 20'
 return f'<svg class="full" viewBox="0 0 100 28" preserveAspectRatio="none" aria-hidden="true"><path vector-effect="non-scaling-stroke" stroke="currentColor" stroke-width="1.5" fill="none" d="{path}"/></svg>'
a+='<div id="map" class="mapbox"><div class="refs"><button id="expandMap" type="button">全屏看图</button><span class="mini">点节点查方法与证据　·　紫色为模拟，绿色为实测，虚线为反馈</span></div><div class="flow">'
a+=node('01','理论与可区分的预测','自我联结可能帮助提取，也可能增加“匹配”反应。错误配对时，两种解释还预期同一方向吗？','theory')+down('定义要解释的差值及其方向')
a+=node('02','提出候选模型','设计 → 参数：均值、线性、Sigmoid、残差 GP。参数 → 行为：漂移时间、身份通道与截止规则。','model-lineage')+down('把设计变量落实到每个试次')+node('03','设计与数据','固定 P、T、W 和配对规则，确认按键、身份、计时起点、遗漏与分析单位。保留错误。','inputs','real full')+fork()
a+=node('04A','参数恢复','固定生成器和真值 → 模拟试次 → 同模型重估。看偏倚、RMSE、真值覆盖。','param','sim')+node('04B','实测拟合','观测选择、RT、遗漏 → 似然与估计。区分 HDDM 采样和 EM 近似。','fit','real')
a+=down('再换生成模型','')+down('检查估计是否可信','')
a+=node('05A','模型恢复','轮换生成器，全部候选重拟合。看混淆矩阵与误选方向。','recover','sim')+node('05B','拟合诊断','看链间一致性、有效样本、曲率、边界堆积及初值敏感性。','diag','real')
a+='<a class="back" href="#inputs">↶ 真值难找回或模型互混 → 调整设计点和约束</a><a class="back" href="#fit">↶ 估计不稳 → 查编码、尺度和参数补偿</a>'+fork(True)
a+=node('06','模型比较　·　谁更能预测留出的数据？','先定留出单位，再逐折重拟合。研究三比较参数 RMSE，研究四补充分析比较试次联合对数得分。','compare')+down('保留每个候选的误差，检查总体得分掩盖了什么')
a+=node('07','后验预测检验 PPC　·　能否重现关键行为？','从拟合后的参数分布生成重复数据，使用相同的截止与统计规则，对比选择、遗漏、RT 分位和身份差。','ppc')+'<a class="back full" href="#theory">↶ 总体接近但非匹配方向错 → 回看机制、约束与可区分的实验操纵</a>'+down('结合恢复能力、估计稳定性及预测局限')
a+=node('08','解释后验参数与结论边界','同次抽样计算身份差，报告区间和适用人群。明确预测优势、可识别性与心理机制的区别。','interpret')+'</div></div>'
a+=sec('theory','候选机制从哪里来？')
a+=pair(card('加工假设　·　正确拒绝是关键','如果学过“正方形＝自己”，圆形配“自己”时应答非匹配。提取配对更顺畅可能帮助确认与拒绝。若只有起点靠近匹配边界，正确拒绝反而要走更远。观察两类判断的 RT、命中和虚报。','研究四参数化|#fit','通道关闭|15/channel.csv'),card('上游联结　·　仍待区分','自我参照、刚学会的配对及记忆提取都可能影响漂移。非匹配时图形和标签身份相反。本实验没有独立操纵联结强度。可平衡训练量、重新配对并做延迟测验，检验优势跟随当前标签还是旧联结。','表 10-2 · 正文第 61 页|pdf','后续检验|#pending'))
a+=sec('pending','进度与证据等级')
a+=table('状态|目前能用的材料|引用边界',[
['<span class="tag">已完成</span>','v5.13 第 5–9 章，修正行为、遗漏敏感性、六条件预测、新实验及跨库比较。第 10–11 章综合解释。','完成计算不等于模型通过检验。第 8 章部分组未收敛。'],
['<span class="tag late">探索性补充</span>',link('时间模型、身份机制和单轮恢复|#supp')+'。另有 '+link('G6 教学案例|reports/HDDM_G6_walkthrough_20261230/教程与结果.md')+'。','同一样本的探索、单组教程与论文主分析分开。独立学习和 ANN 项目不计入五项研究。'],
['<span class="tag check">计划</span>','同批模拟比较删遗漏、截止计错、正式截止似然。多次恢复身份机制，平衡窗口次序，扩展设计点后做端到端验证。','未核实已有完整验证。早期 GP 候选点不能视为已验证的最优设计。'],
['<span class="tag check">待确认</span>','第一批跨组人员独立性。第二批分组依据、实际签署流程及伦理决定。微信补偿已由作者确认，'+link('摘要与方法建议|21/摘要核查与双语建议稿_20261229.md')+' 尚未写回。','组号由主试输入，区块内随机化不能证明随机分组。']])

u=hero('02　代码详情　／　按问题找脚本','从设计映射到行为生成，再用数据检验模型','蓝色链接打开本地脚本、汇总表或核查报告。先区分“给定设计预测哪些参数”和“给定参数会产生什么行为”。')
u+=links('流程图|#workflow','模型谱系|#model-lineage','参数恢复|#param','模型恢复|#recover','拟合诊断|#diag','模型比较|#compare','预测检验|#ppc','参数解释|#interpret','论文外补充|#supp')
u+=sec('model-lineage','两段生成关系　／　先把假设写成可检验的预测')
u+=pair(card('A　设计条件 → 决策参数','研究三用 P（额外练习次数）、T（呈现时长）、W（反应窗）预测两种身份的漂移率 v 和边界间距 a。先用均值或线性关系作参照，再问饱和函数能否表达练习收益递减，最后检验基线残差是否仍有可预测结构。','第 7 章 · 模型定义|old/model_comparison_frozen6.py','六组输入|13/conditions.csv'),card('B　决策参数 → 逐试次行为','漂移率 v 决定平均积累方向和速度，a 表示边界间距，z 表示起点，t₀ 表示非决策耗时。路径先碰哪条边界决定选择，首次到达时间加 t₀ 得到 RT。到截止仍无响应则记录遗漏。再按正确键计算正误。','旧模拟器|old/sim_utils.py','新模拟器|core/simulate.py','时间分段|core/twophase.py'))
u+='<details class="card"><summary>展开研究三的函数、核与固定项 · 式见 §7.2</summary><p>L(x) = 1/(1 + exp(−x))，T、W 使用毫秒，M = T + W。</p><p class="mono">vᵢ = sᵥ · L[0.01(T−100)] · L[k(P−4)] · (1+αᵢ)<br>k = 0.10 − 0.05L[γ(P−32)]<br>a = sₐ · L[0.01(M−600)] · (1+βⱼ)</p><p>搜索两个尺度、α₁、α₂、β₁、β₂、γ。M &gt; 600 时用 β₁，否则用 β₂。六组都在第一分支，不能据此识别 β₂。整体尺度与身份乘数可以相互补偿。固定位置常数不属于已恢复参数。</p><p>t、z 基线取训练均值。每个目标用“估计值 − 基线”拟合独立 GP（常数核 × RBF + 白噪声），加回基线得到预测。最终排名只用两种 v 与 a。旧版加权生成演示不参与这个排名。</p>'+links('六组全量校准 · 不作留出评分|13/cp.csv','折内拟合|13/compare.py')+'</details>'
u+=sec('param','参数恢复　／　已知真值，估得准吗？')
u+=call('模拟阶段 · 选一组真值和与实验一致的观测规则，多次生成数据并重拟合。画真值对估计值的散点及对角线、偏差随遗漏率的变化、区间覆盖图。相关高只能说明排序接近，不能排除系统高估或低估。')
u+='<p>研究二 §6.2–6.3 使用匹配编码修正前的历史配置 C 组均值作参考真值。G3–G8 每组重复 3 次，每人每种身份 130 次，以 2 ms 步长模拟至 T + W，分别做截止计错与删除。另有八档目标遗漏率扫描，每档两次，按实际遗漏率分析。</p>'
rc=data('out/param_recovery_refit/recovery_summary_main_scope.csv')
pairs=data('09/研究二_逐次差值区间.csv')
hits={s:sum(int(v['paired_hit']) for v in pairs if v['scheme']==s) for s in ('drop','censor')}
assert hits=={'drop':15,'censor':18}
u+=table('恢复目标|处理|平均偏倚|RMSE ↓|95% 区间含真值',[[{'v_self':'自我漂移率','SPE_v':'身份差 Δv'}[r['param']],r['scheme'],f"{float(r['bias']):+.2f}",f"{float(r['rmse']):.2f}",str(hits[r['scheme']] if r['param']=='SPE_v' else round(float(r['coverage'])*18))+'/18'] for r in rc if r['param'] in ('v_self','SPE_v')])
u+='<p>偏倚是估计减真值的平均数，RMSE 衡量总体误差。删除遗漏更接近自我 v 的真值，截止计错更接近 Δv 的真值。自我 v 的两种区间均只有 3/18 覆盖。Δv 按同次抽样相减，Drop 的覆盖由旧表 16/18 修正为 15/18。此处没有检验 Sigmoid 的曲线参数，也没有加入正式截止似然作三方比较。</p>'
u+=links('参考真值重跑脚本|old/rerun_recovery_with_refit_truth.py','模拟流程|old/param_recovery_frozen6.py','历史 RMSE 汇总|out/param_recovery_refit/recovery_summary_main_scope.csv','差值覆盖 · paired_hit|09/研究二_逐次差值区间.csv','图 6-2 至 6-4|pdf')
u+=pair(fig(399,'6-3','先看点到对角线的距离。点成直线却偏离对角线时，相关仍可很高。'),fig(402,'6-4','看参数区间能否包含模拟真值。每组柱子只基于 18 次恢复。'))
u+=sec('recover','模型恢复　／　已知生成模型，能认出来吗？')
u+='<p>依次让每个候选当生成器，在相同设计条件下模拟。每一份模拟数据都交给所有候选，以同一种评分选出胜者。按行读混淆矩阵，主对角线是认回次数，非对角线显示哪两个模型容易混淆。</p>'
matrix=data('out/model_comparison/model_recovery_confusion.csv')
names=['均值','线性','Sigmoid','Sigmoid + GP']
u+=table('生成 ↓　胜出 →|均值|线性|Sigmoid|Sigmoid + GP',[[names[i]]+[f'<b style="color:var(--part)">{n} / 40</b>' if j==i else n for j,n in enumerate(list(r.values())[1:])] for i,r in enumerate(matrix)])
u+=call('表 7-3 · 早期配置。在六组预测参数表上加高斯噪声，每个生成模型重复 40 次，以最低聚合 RMSE 判定。含 GP 的 40 次均被选成纯 Sigmoid。这限制了设计对复杂映射的辨别力，不能说明真实过程没有残差。修正配置 C 未重新生成此矩阵。')
u+=links('model_recovery 函数|old/model_comparison_frozen6.py','历史混淆矩阵|out/model_comparison/model_recovery_confusion.csv','身份机制单轮检验|#supp')
u+=sec('fit','实测拟合　／　把一道判断写成似然')
u+=pair(card('研究二　按正确与错误编码','八组各拟合两套 HDDM。Censor 把超时编码为 T + W 时的错误，Drop 删除未作答，二者都保留实际错误。按标签身份分别估 v，a、t、z 跨身份共享。p_outlier = 0，四链各抽 8,000 次，弃前 2,000 次。输出参数迹线与同次抽样的 Δv。','HDDM 拟合|14/fit.py','复算报告|14/研究二复算与论文变更.md'),card('研究四　按匹配键与非匹配键编码','上边界为匹配反应，下边界为非匹配。响应项为所选边界在 RT − t₀ 的首次通过密度，遗漏项为到 W − t₀ 仍未越界的概率。将各项取对数再求和。此处保留截止信息，仍无法单凭超时辨认走神。','逐试次似然|core/likelihood.py','单阶段|core/wfpt.py','阶跃积分|core/twophase.py'))
u+='<div class="card"><h4>研究四 · 公式 (3-1) 至 (3-6) 如何对应假设</h4><p class="mono">d = d_ref + β_T(T−0.1) + S[β_S + β_ST(T−0.1)]<br>v = 匹配时 +d，非匹配时 −d　·　a = a_ref + Δa(W−1.2)　·　z/a = 0.5 + S·dz_S</p><p>这里时间用秒，S 代表屏幕是否出现自我文字。两类判断共享幅度，符号相反。陌生人起点固定居中。各练习组分开估计，β_P 与 β_SP 均固定为零，不能从组内推练习曲线。以上写出下限截断前的形式。</p><p>M-T1 令决策时间超过 T 后漂移乘 ρ，范围 0–3。M-T3 固定 ρ = 1。两者都允许身份影响漂移和起点。比较这两种时间过程不等于比较两种身份机制。按组在变换空间以对角正态分布建模，Laplace 近似个体后验众数与协方差，EM 更新组均值及方差。</p>'+links('参数映射|core/mapping.py','层级估计|core/hier.py','正式执行|exp/stage8_phase_a.py','续算|exp/stage8_phase_a_continue_mt3.py')+'</div>'
u+=sec('diag','拟合诊断　／　参数估计稳定吗？')
u+=pair(card('抽样链 · 表 6-4','先看轨迹混合和重复链，再查秩归一化 R̂ ≤ 1.01，主体及尾部 ESS 均 ≥ 400。实测 96 个组层目标均过线，全部 1,030 项中 1,028 项达标。Drop 的 G1、G3 起点组内标准差仍有问题。不能据此判定行为预测达标。','链诊断代码|14/diagnose.py','分组汇总|14/run01/diagnostic_summary.csv','参数明细|14/run01/diagnostics.csv'),card('近似估计 · 表 8-3','看迭代轨迹、参数是否贴边、Hessian 最小特征值和参数补偿。M-T1 运行 12 轮尚未收敛，27/29 人的 ρ 众数超过 2.65，第 2 组最小特征值为负。M-T3 四组曲率均正，只有第 4 组严格收敛。不能据此判恒定漂移胜出。','模型诊断实表|15/model.csv','审阅依据|15/研究四交稿核查.md'))
u+=pair(fig(413,'6-5','按组找 R̂ 偏高和 ESS 偏低的项目，再回查具体参数的迹线。'),fig(416,'6-6','看两种身份的漂移率是否同向移动，再看其差值。别用两条边际区间代替差值后验。'))
u+=sec('compare','模型比较　／　预测未见条件的参数')
u+='<p><b>① 构表</b>　修正配置 C 取研究二截止计错的 G3–G8，65 份记录、16,900 个匹配试次，含 3,485 次遗漏。每行是一组 P、T、W 和参数估计，预测对象并非原始 SPE。</p><p><b>② 留一整组</b>　每折仅用其余五组拟合。均值取训练平均，线性模型对训练 P、T、W 标准化后最小二乘拟合。两种非线性模型使用相同差分进化预算，混合模型再从训练残差拟合 GP。六组轮流留出，得到 6 × 4 × 3 = 72 条目标预测。</p><p><b>③ 相同损失</b>　每个目标先跨六折求 RMSE，再对三项等权取算术平均。看逐折预测与实测偏离，越小越好。横条为聚合误差，均使用同一比例尺。</p>'
scores=data('13/scores.csv')
folds=data('13/folds.csv')
assert len(folds)==72
for r in scores:
 for k in ['v_self','v_stranger','a']:
  vs=[(float(q['obs'])-float(q['pred']))**2 for q in folds if q['model']==r['model'] and q['target']==k]
  assert len(vs)==6 and abs((sum(vs)/6)**.5-float(r[k]))<1e-6
u+=table('候选|自我 v|陌生人 v|边界间距 a|聚合 RMSE ↓',[[names[i]]+[f'{float(r[k]):.3f}' for k in ['v_self','v_stranger','a']]+[f"""{float(r['aggregate']):.3f}<i class="score" style="width:{float(r['aggregate'])/3.332*100:.1f}%"></i>"""] for i,r in enumerate(scores)])
u+=call('表 7-1 · 均值基线最低，纯 Sigmoid 的自我漂移率误差最低。加入 GP 后聚合误差增加约 0.028。留出 G6 时，训练时长最长 100 ms，却要外推到 500 ms，线性误差尤其大。六折训练集高度重叠，不能推广为普遍模型排序。')
u+=links('修正 C 输入核对|12/run01/audit.csv','六组参数|13/conditions.csv','比较入口|13/compare.py','四种模型实现|old/model_comparison_frozen6.py','72 条预测|13/folds.csv','评分|13/scores.csv')
u+=pair(fig(462,'7-1','逐个留出组比较观测参数估计与纯 Sigmoid 的预测。'),fig(465,'7-2','对应左图同一组和目标，检查 GP 修正是缩小还是放大偏差。'))
u+=sec('ppc','后验预测检验　／　生成出来的行为像观测吗？')
u+='<p>从同一后验抽样中联合取参数，按原设计、人数、时限与试次数生成重复数据，逐次用相同筛选规则计算统计量。画预测区间与观测点，比较分位曲线、条件差、正确率和遗漏。区间偏离说明模型遗漏了某种结构，不能直接指定是哪种心理过程。</p>'
pp=data('12/run01/ppc.csv')
def cover(m):
 rr=[r for r in pp if r['metric'] in [k+'_'+m for k in ['all','self','other']]]
 assert len(rr)==18
 return sum(r['inside']=='True' for r in rr)
u+=table('研究三 · 表 7-4|遗漏计错正确率|仅响应正确率|正确 RT 均值|正确 RT 中位数|遗漏率',[['观测落入 95% 预测区间']+[str(cover(x))+'/18' for x in ['acc','resp_acc','rt','med','om']]])
u+='<p>修正 C 从个体迹线联合抽样 200 次，按每种身份 130 次模拟，z 直接使用比例。每项 18 格 = 六组 × 合并、自我、陌生人，三种汇总共享试次。例：G3 遗漏实测 36.6%，预测中位数 24.9%。这里查行为，参数恢复中的 18 次则查模拟真值。</p>'
u+=links('PPC 实现|12/check.py','逐项区间与观测|12/run01/ppc.csv','配置说明|12/配置C补充报告.md')
u+=pair(card('研究四 · 条件性 PPC','固定组层估计后检验个体预测。第 10、50、90 百分位的预测减观测为 −91.9、−49.7、+144.8 ms。快端太快，慢端太慢。被试等权的响应正确率 .825 → .869，遗漏 .181 → .236。按窗口再看，1,200 ms 的遗漏高估最大，不能排除区块顺序。','窗口拆分|06/summary.csv','复核图|06/W.png','复核代码|06/check.py'),card('读图时要区分三种区间','恢复覆盖看真值是否落入参数区间。PPC 看观测统计量是否落入模型生成的预测区间。行为交互的 95% 置信区间描述被试平均差值的不确定性。三者不能互换。','行为区间 · TXT 行|15/behavior.csv','组别诊断|15/model.csv'))
u+=pair(fig(481,'7-4','核对观测点是否落入 95% 预测区间，区分集中偏高和偏低。'),fig(488,'7-6','同时看正确率与正确 RT 的快慢分位，检验均值是否掩盖尾部偏差。'))
u+=sec('interpret','解释后验　／　把参数带回判断任务')
u+='<p>研究二用同一抽样中的 v_self − v_stranger 构成 Δv 的后验，再看均值、95% 可信区间和方向。两套流程共享观测数据，区间重叠不能当作流程差异的显著性检验。研究四的 β_S 是参考时长处的漂移幅度差，dz_S 是起点比例偏移。应结合收敛、模型限制与两类判断的预测解释。</p>'
u+=call('第 2 组示例 · 匹配和非匹配的实测优势分别是 +47、+1 ms。原模型预测 +56、−29 ms，关闭起点偏移后变成 +11、+5 ms。仅固定其他参数做通道关闭，未重拟合，且本组未严格收敛。不能换算成机制贡献率。')
u+=links('同次抽样与比较|14/compare.py','通道模拟程序|15/channel.py','表 8-6 数据|15/channel.csv')

u+=sec('supp','补充分析　／　与论文主拟合分开阅读')
u+=call('已探索 · 同一 29 人、已见条件，每人每格留 2 次。训练 13,753 次，测试 2,784 次。固定组内 logit 标准差 0.55，混合 0.5% 随机反应，以正则化点估计预测。比较选择、时间与遗漏的联合对数得分，越高越好。留出集被重复使用，不能算独立外部验证、完整后验或三模型 PSIS-LOO。')
u+=pair(card('时间过程　·　同一划分','M-T2 爬升比 M-T3 恒定高 111.94，比 M-T1 阶跃高 26.42。动态模型倍率靠近上界。原论文只以 M-T3 为工作模型，未获得可直接比较的逐试次留一结果。','补充报告|core/time_compare_audit/研究四_时间模型补充比较.md','配对得分|core/time_compare_audit/diagnostic_v1/contrasts.csv','拟合代码|core/time_compare_audit/fit.py'),card('身份机制　·　单轮恢复','无身份差、仅漂移、仅起点、双机制分别重拟合。爬升和恒定下双机制总分最高，但正确拒绝的方向仍错。模拟中每种机制只生成一套数据，四次均选回，不能报告稳定的恢复率。','身份报告|core/identity_compare/研究四_身份机制比较与单轮恢复.md','得分|core/identity_compare/contrasts.csv','恢复实现|core/identity_compare/recovery.py','单轮结果|core/identity_compare/selection.csv'))
u+='<p>继续排查：允许共同匹配偏好与自我额外偏移后，非匹配反向预测减弱。再加入两身份共享的非匹配漂移项，两次划分都未恢复两类优势的正确方向。该联合检验未加入身份 × 匹配性交互。</p>'
u+=links('反向预测核查|core/identity_compare/mismatch_audit/不匹配反向预测核查.md','仅放宽起点|core/identity_compare/start_audit/研究四_起点约束检验.md','联合放宽|core/identity_compare/joint_audit/研究四_联合放宽检验.md','两次划分|core/identity_compare/joint_audit/predictions.csv','返回建模图|#workflow')
v=hero('03　数据分析概览　／　v5.13','先对齐分母，再看自我优势','第一批按记录分析，第二批按人筛选，研究五按数据集排名。以下标明统计单位与筛选范围。点击研究编号可回查方法。')
v+=links('一 · 历史设计|#r1','二 · 遗漏|#r2','三 · 预测|#r3','四 · 新实验|#r4','五 · 参照分布|#r5','建模流程|#workflow')
v+=sec('inputs','数据入口　／　同名变量如何对齐')
v+=table('来源|分析单位与设计|记录和预处理|输出',[
['历史实验','原 1–6、8、9 组 → G1–G8。P、T、W 同时变化。','旧程序在呈现后记录反应，截止按 T + W。按编号恢复图形身份，奇数圆形、偶数正方形代表自我；按正确键核验。','87 份记录，不假定 87 名独立被试。'],
['新实验','55 人 × 576 次。共同学习 60 秒，再做 0、8、32、120 次额外练习之一。','T 约 33.3、83.3、150、250 ms；W 从刺激出现起算，固定 800 → 1,200 → 1,800 ms。每块 4 × 2 标签 × 2 匹配性 × 12 次。','基于 TXT 的 29 人主分析。新旧 W 起点不同。'],
['参照库','SPE_Database 主库，按文件校验值冻结。','按图形标准化身份选匹配记录；新实验按文字身份。重新配对时两者可能不一致。','70 项有效对比，40 个来源目录。']])
v+=links('原始组别核验|10/研究一匹配编码与重跑范围.md','新实验源码|exp/exp_matlab/Exp_Design_Formal.m','组号输入|exp/exp_matlab/exp_ask_subject_info.m','解析|exp/read_formal_data.py','清洗文件清单|18/manifest.csv')
v+=sec('r1','研究一　｜　哪些判断被记录？')
v+='<p>第 5 章 · 先检查是否能直接比较八组。每份 520 次正式判断，合计 45,240 次。下表按全部正式试次计遗漏；RT 只取 150 ms 至 T + W 内的正确反应，含匹配与非匹配。先求个人各身份均值差，再按组平均。</p>'
g=data('11/结果/表5-2修正.csv')
assert len(g)==8 and sum(int(r['trials']) for r in g)==45240
v+=table('组别|记录|P 次|T ms|W ms|遗漏率|ΔRT ms',[[f"G{r['groupID']}",r['n'],r['P'],round(float(r['T'])*1000),round(float(r['W'])*1000),f"""{float(r['omission_pct']):.1f}%<i class="score" style="width:{float(r['omission_pct'])}%"></i>""",f"{float(r['rt_ms']):+.1f}"] for r in g])
v+=call('表 5-1 换为 22,620 次匹配判断，按正确 RT 和遗漏计错的正确率做组间比较。ΔRT 与 ΔACC 的 F(7,79) 分别为 6.276、5.224，均 p &lt; .001。差异不能单独归因于 W。G1、G6 匹配遗漏率为 72.3%、6.7%，与上表分母不同。')
v+=links('复算脚本|11/研究一复算.py','匹配子集|11/结果/表5-1修正.csv','全部正式|11/结果/表5-2修正.csv','组间检验|11/结果/组间检验.csv','修正说明|11/研究一修正与结论.md')
v+=sec('r2','研究二　｜　同一批遗漏，改变编码会怎样？')
v+=pair(card('实测敏感性　·　控制其他设置','22,620 次匹配中 7,016 次遗漏。截止计错保留全部，删除后余 15,604 次。八组自我 v 均升高，增量 0.71–6.71；Δv 变化 0.007–0.542。两种身份的共同移动可在相减时抵消。实测无真值，不能判断哪种编码更准。','流程对照|14/run01/comparison.csv','重跑说明|14/研究二复算与论文变更.md','拟合诊断|#diag'),card('模拟误差　·　估计目标不同','已知真值时，两种方法对单一漂移率与身份差值的误差排序相反。另有遗漏概率网络 OPN 概念验证，940 个测试输入中 279 项低于 0、14 项高于 1。没有接入正式拟合。研究四直接使用生存概率。','恢复结果|#param','第 6 章原表|pdf','截止似然|#fit'))
v+=sec('r3','研究三　｜　能否由设计预测未见组的决策参数？')
v+=pair(card('六个设计组合　·　预测受限','P 只有 8 和 120 两个水平，其中仅一组为 8。六折比较的均值基线误差最低。GP 未改善纯 Sigmoid 的预测，早期网格不确定性选点仍属探索。','比较流程与 RMSE|#compare','设计输入|13/conditions.csv'),card('先分清目标　·　三项检验','留一条件预测的是参数表；早期模型恢复问能否认出映射；修正 C 的 PPC 问拟合参数能否生成行为。三者都不能单独证明哪组 P、T、W 最优。','恢复矩阵|#recover','PPC 覆盖|#ppc','配置版本|13/修订与交稿核查.md'))
v+=sec('r4','研究四　｜　自我标签帮助辨别，还是促进匹配反应？')
v+=call('第 4、8 章 · 最长窗口的遗漏率低于 10% 者 30 人，再排除 1 名快速且接近机会水平的作答者，主分析 29 人（8 / 6 / 8 / 7）。16,704 次中，155 次响应早于 200 ms，81 次呈现偏差超过 16.7 ms，重叠 69 次。去掉 167 次后保留 16,537 次 = 13,541 次响应 + 2,996 次遗漏。')
v+=table('已响应口径 · 逐人等权|全部|匹配|非匹配|匹配减非匹配',[
['个人中位数 ΔRT','32.7 ms','49.0 ms','13.6 ms','35.3 ms，95% CI [15.5, 55.2]'],
['ΔACC','4.4 个百分点','9.5 个百分点','−1.1 个百分点','10.6 个百分点，95% CI [7.1, 14.1]']])
v+='<p>差值按未取整值计算。仅看正确作答，匹配与非匹配优势为 56.2 和 14.9 ms。事后比较中 Δd′ = +0.45，Δc = −0.27，两者共享命中与虚报信息，不能分别当作漂移和起点的独立证明。固定窗口次序混入熟练与疲劳，主样本也不代表所有高遗漏者。</p>'
v+=links('筛选入口|core/stage8_run.py','行为复核|15/audit.py','行为结果 · TXT|15/behavior.csv','机制模型|#fit','预测误差|#ppc','解释边界|#interpret')
v+=pair(fig(536,'8-1','对照分布尾部、个人差异与练习组。组间变化不能当作同一人学习曲线。'),fig(551,'8-2','将匹配与非匹配分开，再对照辨别力和判据，避免从单个参数反推机制。'))
v+=sec('r5','研究五　｜　同一批人换一套计算规则')
v+='<p>第 9 章 · 主库本地版本 d2d2bb7。50 个目录 → 95 个清洗文件 → 91 个逻辑数据集。4 项缺少图形身份、1 项无可用自我单元，86 项产生记录，85 项至少有一个有效身份对比。自我与陌生人两项指标均可算的有 70 项。</p>'
v+=table('29 人，逐步重算|ΔRT|ΔACC|变化来源',[
['全部作答','32.7 ms','4.4 个百分点','个人中位数差再平均'],
['仅匹配作答','49.0 ms','9.5 个百分点','仅改变判断类型，6,955 次'],
['匹配且正确','56.2 ms','沿用 9.5','RT 限正确，ACC 仍用匹配作答'],
['改用 RT 均值','53.0 ms','沿用 9.5','更换汇总量'],
['数据库规则','47.1 ms','沿用 9.5','150–3,000 ms 内 5,899 次，MAD 修剪后 5,803 次']])
v+='<p>被试内合并身份，至少 10 次且 MAD &gt; 0 时保留绝对修正标准分不超过 3.5 的 RT。匹配正确率要求 ACC 为 0 或 1，各指标每人每身份至少 5 次。先人内相减，再对人等权。数据集等权，百分位 = 100 ×（较小个数 + 0.5 × 同值个数）/ 有效数。</p>'
pos=data('18/position.csv')
assert len(pos)==10 and pos[0]['nRT']=='70'
v+=table('参照方案 · 表 9-3|单位数|RT 中位 ms|ACC 中位（百分点）|RT 百分位|ACC 百分位',[[n,r['nRT']]+[f"{float(r[k])*(100 if k=='medianACC' else 1):.1f}" for k in ['medianRT','medianACC','rankRT','rankACC']] for n,r in zip(['主分析','两指标共同被试','正确率限正 RT','自我匹配与可辨主阶段','来源目录等权','排除身份不一致项','联合限制','仅几何图形','几何图形严格筛选','仅期刊数据'],pos)])
v+=call('九种变动下，速度优势低于、正确率优势高于各自中位数。联合限制排除 4 项已知身份不一致，限定任务、可辨主阶段及正 RT。严格几何图形另要求标签可核对。70 个对比来自 40 个目录，存在材料、阶段和遗漏编码差异，不能当作独立研究的元分析。')
v+=links('主库构表|18/baseline70.py','研究四重算|18/check70.py','分步区间|18/experiment.csv','来源|18/sources.csv','稳健性|18/position.csv','图 9-1|18/图9-1.png','回到研究主线|#p1')

v+=pair(fig(607,'9-1','同一批人的速度和正确率在各自分布中位置不同。'),card('从效应回到设计','先定义是要测量匹配优势、正确拒绝还是两者的差。再根据目标确定试次构成、时限及能区分候选机制的条件。当前证据不足以确定单一最优设计。','五项研究|#p1','完整建模流程|#workflow','第 10–11 章|pdf'))
h=h.replace('</style>', '</style>'+css,1).replace('· 项目管理页</title>','· v5.13 论文总览</title>')
h=re.sub(r'<div class="sub">.*?</div>','<div class="sub">论文项目总览　·　v5.13　／　2026-12-28 成稿　·　2026-12-30 核查</div>',h,count=1)
h=re.sub(r'<div class="note">数字均搬自.*?</div>','<div class="note">正文、探索与计划分列　·　链接打开本地证据</div>',h,count=1)
for i,new in enumerate([a,u,v],1):
 start=f'<section id="p{i}" class="page">'
 x,y=h.split(start);old,z=y.split('</section>',1)
 old=old.replace('id="model-lineage"','id="previous-lineage"')
 h=x+start+'<div class="now">'+new+'</div><details class="archive" id="archive'+str(i)+'"><summary>历史存档 · v5.6 ／ '+['旧流程图、假设与进度','旧模型谱系与 91 个文件索引','旧样本快照与资产表'][i-1]+'（展开）</summary><div class="oldcontent"><p class="cue">以下原文为 2026-12-12 旧快照。“当前”“正式”等字样仅指当时版本，样本与配置以本页上方 v5.13 为准。</p>'+old+'</div></details></section>'+z
h=re.sub('<footer>.*?</footer>',f'<footer>依据 v5.13 第 3–11 章及附录 A–F。原始研究与论文外探索分列。<a href="{backup.name}">打开完整旧页</a>　<a href="审校记录_20261130.md">历史审校</a>　<a href="01_研究逻辑/P_T_W_选点依据_20261130.md">选点依据</a></footer>',h,flags=re.S)
js="""(function(){
 const labels=[...document.querySelectorAll('.tabs label')];
 function select(n){
 document.getElementById('tab'+n).checked=true;
 labels.forEach((l,i)=>l.setAttribute('aria-pressed',String(n===i+1)));
 }
 function jump(){
 let key=location.hash.slice(1);
 if(!key){select(1);return}
 if(/^tab[123]$/.test(key))key='p'+key.slice(-1);
 const el=document.getElementById(key);
 if(!el){select(1);return;}
 const page=el.closest('section.page');
 if(!page)return;
 select(+page.id[1]);
 for(let x=el;x;x=x.parentElement)if(x.tagName==='DETAILS')x.open=true;
 requestAnimationFrame(()=>/^p[123]$/.test(key)?scrollTo(0,0):el.scrollIntoView({block:'start'}));
 }
 labels.forEach((l,i)=>{
 l.tabIndex=0;l.setAttribute('role','button');l.setAttribute('aria-controls','p'+(i+1));
 l.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();l.click()}});
 l.addEventListener('click',()=>{select(i+1);if(location.hash!=='#p'+(i+1))location.hash='p'+(i+1);else jump()})
 });
 window.addEventListener('hashchange',jump);
 document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(a&&a.hash===location.hash)jump();if(a&&document.fullscreenElement)document.exitFullscreen().then(jump)});
 const btn=document.getElementById('expandMap');
 if(!document.fullscreenEnabled)btn.hidden=true;
 btn.onclick=()=>document.fullscreenElement?document.exitFullscreen():document.getElementById('map').requestFullscreen();
 document.addEventListener('fullscreenchange',()=>btn.textContent=document.fullscreenElement?'退出全屏':'全屏看图');
 jump();
})();
"""
h=h[:h.index('(function(){',h.index('</footer>'))]+js+h[h.index('(function(){',h.index('var h=location.hash')):]
(w/'index.html').write_text(h,encoding='utf-8')
print(len(h),len(folds),hits)

