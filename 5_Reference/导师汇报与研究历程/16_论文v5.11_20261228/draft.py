from pathlib import Path
import docx,re
f=Path('5_Reference/05_交付件')
src=next(f.glob('毕业*v5.10*.docx'))
doc=docx.Document(src)
p=doc.paragraphs;t=doc.tables
from docx.shared import Pt
from docx.enum.text import WD_COLOR_INDEX
from docx.text.paragraph import Paragraph
from copy import deepcopy
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import csv,hashlib
d=Path(__file__).resolve().parent
proof=d.parent/'15_研究四交稿检查_20261227'
def rows(n):
 with (proof/n).open(encoding='utf-8-sig') as stream:return list(csv.DictReader(stream))
b={(x['metric'],x['contrast']):x for x in rows('behavior.csv') if x['source']=='TXT' and x['n']=='29'}
assert round(float(b['correct_RT','interaction']['diff']),1)==41.3
assert sum(int(r['rho_above_2.65']) for r in rows('model.csv'))==27
assert len(p)==738 and p[499].text.startswith('第8章') and len(t)==38
def write(para,value):
 for link in para._p.xpath('./w:hyperlink'):para._p.remove(link)
 runs=para.runs or [para.add_run()]
 for r in runs:r.text=''
 runs[0].text=value
def put(i,text):write(p[i],text)
def add(i,text,mark=False):
 para=p[i].insert_paragraph_before(style=p[507].style)
 if para._p.pPr is not None:para._p.remove(para._p.pPr)
 para._p.insert(0,deepcopy(p[507]._p.pPr))
 run=para.add_run(text)
 run._r.insert(0,deepcopy(p[507].runs[0]._r.rPr))
 if mark:
  run.font.highlight_color=WD_COLOR_INDEX.YELLOW
  run.font.size=Pt(10.5)
  para.paragraph_format.keep_together=True
 return para
def cell(k,i,j,value):write(t[k].cell(i,j).paragraphs[0],value)
put(26,'研究四在四个练习量组内改变刺激时长与反应窗。55 人中有 29 人进入主分析。已响应试次中，自我标签下的个人反应时中位数平均短 32.7 ms，正确率高 4.4 个百分点。事后分析显示，匹配判断的反应时优势比非匹配判断大 35.3 ms，95% 置信区间为 [15.5, 55.2] ms。仅分析正确反应时，这一差异仍为 41.3 ms。自我标签下辨别力较高，匹配判据较宽松。自由估计漂移倍率时模型未收敛，固定倍率后仅一组严格收敛。模型未能同时复现两类判断的反应时优势。')
put(34,'Study 4 varied stimulus duration and response windows within four practice groups. Among the 29 of 55 participants analyzed, self labels reduced individual median RTs by 32.7 ms on average and increased accuracy by 4.4 percentage points on responded trials. In post hoc analyses, the RT advantage was 35.3 ms larger on matching than nonmatching trials (95% CI [15.5, 55.2] ms). The difference was 41.3 ms for correct responses alone. Self labels were associated with higher sensitivity and a more liberal match criterion. The free drift multiplier model failed to converge. With the multiplier fixed, only one group met the convergence criterion. The model did not reproduce the RT advantages for both judgments simultaneously.')
put(501,'研究三检验了能否由实验条件预测决策参数。若要据此选择实验条件，还须明确希望测到的自我优势反映什么过程。以学过“正方形代表自己”的被试为例，看到正方形与自我标签同时出现时，更快提取联结和更倾向于回答匹配，都可能缩短反应时。')
put(502,'两种解释在非匹配判断上给出不同预测。看到圆形与自我标签时，若自我标签有助于提取正确联结，被试可能更快排除错误配对。若起点偏向匹配边界，正确拒绝则需要积累更多反向证据。只考察匹配试次难以区分这两种可能。')
put(503,'研究四考察自我优势是否随匹配性改变，并检验同一组模型参数能否同时解释两类判断（Q4）。针对研究一、二揭示的遗漏问题，新实验从刺激出现时记录按键，模型将截止时仍未作答的试次纳入似然。')
put(504,'行为分析比较两类判断中的身份差值，并由命中与虚报估计辨别力和判据。模型分析进一步考察漂移率和起点如何影响两类判断，同时检验漂移时间假设、参数估计的稳定性与行为预测。匹配性分解和信号检测分析均为事后分析。')
put(507,'完成实验的 55 名被试年龄为 20–32 岁（M = 22.75，SD = 1.98），其中女性 50 名、男性 5 名，均为右利手。按第4.2节所述流程，最长反应窗遗漏率低于 10% 的有 30 人，正式名单另排除一名反应快且正确率接近机会水平的被试，主分析纳入 29 人（52.7%）。')
add(508,'主分析被试年龄为 20–25 岁（M = 22.76，SD = 1.33），其中女性 24 名、男性 5 名。练习量为 0、8、32 和 120 次的四组分别有 8、6、8 和 7 人。以下行为分析和模型拟合均使用这 29 人的记录，逐试次筛选见第3.3节。')
for s in ['招募｜实际招募渠道、对象及入组条件。','分组｜四个练习量组的实际分配方法，是否随机。','知情同意与补偿｜实际告知、签署方式与时间，补偿金额及发放方式。','伦理审查｜正式批件所列机构全称、批准编号、日期及本实验适用范围。']:add(508,'【待补·'+s+'】',True)
put(508,'部分组的行为指标未达到目标精度，练习量组间差异仅作描述。第4章另报告采用两种筛选规则所得的行为结果。')
add(510,'被试先学习圆形、正方形与“自我”“生人”的配对关系，联结规则呈现 60 s。奇数编号以圆形代表自我，偶数编号以正方形代表自我。被试用 F、J 键判断图形和文字是否匹配，匹配键按编号以 F、J、J、F 循环分配。各组随后按指定次数练习，练习时反馈正确、错误或未响应。零练习组完成联结学习后直接进入正式阶段。')
put(510,'每个正式试次呈现图形和标签 T ms（33.3、83.3、150 或 250 ms），立即掩蔽 200 ms，随后为空屏。反应窗 W 从刺激出现起算，记录窗内首次有效按键。每个区块内，4 种时长、2 种标签和 2 种匹配状态完全交叉，每格 12 次，共 192 次。身份按文字标签编码，非匹配时图形所联结的身份与标签相反。')
put(513,'按第3.4节式（3-1）至（3-6）建模。相同身份和时长下，匹配与非匹配共享漂移幅度，漂移方向相反。β_S 表示 T = 100 ms 时的漂移幅度身份差，β_ST 表示该差值随时长变化的斜率。他人条件的起点固定在两边界中间，自我条件可偏移 dz_S，正值表示更靠近匹配边界。此设定没有单独估计两种身份共有的匹配偏好。')
add(514,'两种时间模型均允许身份影响漂移和起点。M-T1 在决策时间 τ = T 时将漂移率乘以 ρ（0–3），M-T3 固定 ρ = 1。切换时点由模型设定，不能据此确定物理掩蔽何时影响证据加工。图3-3的渐降曲线仅示意备选假设。各练习量组分开拟合，固定 β_P = β_SP = 0。')
put(516,'主要行为指标为已作答试次的反应时中位数和正确率。逐人计算反应时差（他人减自我）与正确率差（自我减他人），以双侧配对检验和 95% 置信区间评估。交互量为匹配与非匹配条件的身份差之差。另以仅正确反应的反应时及遗漏计错的正确率作事后敏感性检查。')
add(517,'模型诊断检查 ρ 的边界聚集、超参数 Hessian 与 EM 收敛。固定组层估计后，检验五个反应时分位数、正确率和遗漏率的条件性预测。最后固定其余参数，关闭不同身份参数，观察两类判断的预测如何改变。')
put(523,'图8-1展示两种身份的反应时分布、分位差与个体结果。尽管分布高度重叠，每位被试的反应时中位数差均为正。')
put(526,p[526].text+' D 的分组差值不用于推断练习的因果效应。')
put(529,'按身份和匹配性将每人的已响应试次分为四格（表8-2）。先考察两类判断的自我优势是否不同，再分别描述各条件的优势。')
add(533,'仅保留正确反应后，匹配和非匹配判断的平均反应时优势分别为 56.2 和 14.9 ms，相差 41.3 ms，95% CI [22.9, 59.8]，t(28) = 4.59，p < .001。将遗漏计错后，正确率优势分别为 11.63 和 0.03 个百分点，交互量为 11.6 个百分点，95% CI [7.6, 15.6]。两项事后检查均显示匹配判断的优势更大。')
put(534,p[534].text+' 图8-2C 取个人中位数的均值，与本表第二列的汇总方式不同。')
put(541,'自我标签下命中率较高，虚报率差异较小。辨别力与判据由同一组命中率和虚报率计算，二者的变化不能独立证明漂移率和起点均受身份影响。下文考察模型能否在同一组参数下复现两类判断。')
put(546,'原层级拟合未取得两种模型可直接比较的逐试次留一预测结果。下文固定 ρ = 1，以 M-T3 为工作模型检查预测偏差。现有证据不足以确定漂移率在刺激结束后是否改变。')
put(553,'按被试等权平均，已响应正确率的观测值为 .825，预测值为 .869，高估 4.4 个百分点。遗漏率的观测值为 .181，预测值为 .236，高估 5.5 个百分点。第8.3.1节的 .822 按响应试次池化，两者权重不同。')
put(555,'在 800、1200 和 1800 ms 区块，遗漏率分别高估 2.8、8.9 和 4.5 个百分点。遗漏偏差在 1200 ms 区块最大，反应时第 90 百分位的偏差则在 1800 ms 区块最大。区块顺序固定，不能把偏差归因于反应窗本身。')
put(558,'表8-5 M-T3 四个练习量组的身份参数描述性估计')
put(562,'注：实测为第 2 组 6 人已响应试次的池化结果，反应时取中位数。模拟使用同一人的 48 个设计单元，每格抽样 600 次，种子为 11。ΔRT 为他人减自我，ΔACC 为自我减他人。各行均未重新拟合或积分个体差异。')
tab=t[29];tab.rows[4]._tr.addnext(deepcopy(tab.rows[4]._tr))
for i,r in enumerate(rows('channel.csv')):
 idx=[1,2,3,4,6,5,7][i]
 name=['全部开启','关闭起点偏移 dz_S','关闭 β_S','关闭 β_ST','关闭三个身份参数','仅保留起点偏移¹','实测（第 2 组池化）'][i]
 for j,txt in enumerate([name,*[f'{float(r[k]):+.0f} ms' for k in ['match_ms','nonmatch_ms']],*[f'{float(r[k]):+.3f}' for k in ['match_acc','nonmatch_acc']]]):cell(29,idx,j,txt.replace('-','−'))
put(562,p[562].text+' ¹ 同时关闭 β_S 与 β_ST，保留 dz_S。')
put(563,'第 2 组实测的匹配优势为 47 ms，非匹配条件下两种身份几乎持平（+1 ms）。全部开启时，模型预测匹配优势为 56 ms，非匹配时却预测自我标签下慢 29 ms。关闭起点偏移后，非匹配预测接近实测（+5 ms），匹配优势则降至 11 ms。')
put(564,'在补充模拟中，同时关闭两个漂移身份参数，仅保留起点偏移，模型仍能产生 42 ms 的匹配优势，但预测自我标签下的非匹配判断慢 40 ms。只看匹配试次容易高估这一解释对整个任务的适用性。')
put(565,'第 2 组尚未严格收敛。以上结果描述单个模板对参数变化的敏感性，不能将关闭前后的差值换算为机制贡献率。三个身份参数均关闭后仍有小幅波动，可能来自有限抽样。另一次使用简化设计的分位数校准见附录E。')
put(566,'附录E　研究四简化条件下的分位数校准')
p[566].style=p[734].style
p[566].paragraph_format.page_break_before=True
for i in range(566,571):p[736]._p.addprevious(p[i]._p)
put(570,p[570].text+' 此校准只描述简化设计中的参数组合，不能据此判定自我标签仅通过起点影响判断。')
put(572,'自我标签带来的反应时和正确率优势在匹配判断中更明显。排除错误作答后，反应时交互仍然存在。非匹配判断的反应时差较小，简单效应未校正多重比较，正确率也未显示明确优势。因此，本研究更有把握回答的是两类判断的优势大小是否不同。')
put(573,'辨别力提高与匹配判据降低均与行为结果相容。在第 2 组模板中，起点偏移可以产生与实测接近的匹配优势，却同时预测出实测中未见的非匹配反应代价。结合部分组未收敛及整体预测偏差，现有模型尚不能确定两条决策通道的相对贡献。')
put(574,'自我标签还可能使刚学会的图形联结更易提取。当前任务中，标签与图形身份的关系由匹配性决定，联结强度也未独立操纵。区分自我参照与联结学习仍需改变学习量或重新配对，并在完整试次设计下检验参数恢复。')
add(575,'两类判断的优势大小不同，汇总时纳入的试次构成也会影响研究之间的比较。改变汇总权重与改变实验中的匹配概率是两个问题，后者还可能改变判断策略。研究五先统一试次范围和汇总规则，再考察本研究在既有结果中的位置。')
put(636,'第8章第 2 组的非匹配判断中，两种标签下的实测反应时几乎相同，模型却预测出明显的自我反应代价。附录E的简化校准接近总体中位差和正确率差，仍未复现分位差的形状。区分两种解释需要同时考察两类判断和反应时分布。表10-2列出可在独立样本中检验的预测。')
put(720,p[720].text.replace('下列历史脚本','15 为研究四交稿核查。下列历史脚本'))
add(730,'研究四的正确反应、遗漏计错和收敛复核见 15/audit.py。表8-6 的各行由 15/channel.py 按 M-T3 固定项复算。分窗口的条件预测汇总见 06_遗漏率预测核查/summary.csv。')
for j,v in enumerate(['通道关闭模拟','第 2 组模板，见表8-6','15/channel.py','2026-12-28'],1):cell(35,27,j,v)
for rr in tab.rows:
 for c in rr.cells:
  for z in c.paragraphs:
   z.paragraph_format.space_before=Pt(0);z.paragraph_format.space_after=Pt(0);z.paragraph_format.line_spacing=Pt(15)
for idx in [524,525,538,539,533,561]:p[idx].paragraph_format.keep_with_next=True
p[736].paragraph_format.page_break_before=True
p[509].paragraph_format.page_break_before=True
assert len(doc.inline_shapes)==26 and len(t)==38
out=f/'毕业论文_蔡振辛_初稿v5.11_研究四修订稿_20261228.docx'
doc.save(out)
print(out,hashlib.sha256(src.read_bytes()).hexdigest())

