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

import docx
from PIL import Image
from docx.oxml.ns import qn
f=Path('5_Reference/05_交付件')
doc=docx.Document(next(f.glob('毕业*v5.9*.docx')))
p=doc.paragraphs;t=doc.tables
def write(z,val):
 for link in z._p.xpath('./w:hyperlink'):z._p.remove(link)
 runs=z.runs or [z.add_run()]
 for rr in runs:rr.text=''
 runs[0].text=str(val)
def put(i,y):write(p[i],y)
def rep(i,x,y):
 assert x in p[i].text,(i,x)
 put(i,p[i].text.replace(x,y))
def cell(k,i,j,y):write(t[k].cell(i,j).paragraphs[0],y)
def row(k,i,vals,start=0):
 for j,val in enumerate(vals,start):cell(k,i,j,val)

def pair(r,mode):
 return f"{r[mode+'_mean']:+.2f} [{r[mode+'_lo']:.2f}, {r[mode+'_hi']:.2f}]"
assert x.both_ok.all()
rep(25,'研究二在模拟中发现，','研究二发现，删除遗漏后八组的自我漂移率估计均升高，身份差的变化较小。模拟中，')
rep(33,'Study 2 compared','In Study 2, dropping omissions yielded higher self drift estimates in all eight groups. We compared')
put(349,'短窗口组的遗漏提示，估计漂移率时需要说明如何处理未作答试次。研究二先在这 87 份记录中检验参数对遗漏处理的敏感性，再以已知真值的模拟评估偏差。研究三考察跨条件预测。')
put(357,'沿用研究一的 87 份记录和 22,620 个匹配试次。Censor 将 7,016 次遗漏编码为截止时刻 T + W 的错误反应。Drop 只保留 15,604 次作答，包括正确与错误反应。两套流程均保留每份记录的两种身份，不额外剔除错误反应。')
put(358,'在八组内分别拟合两种 HDDM，共 16 次。统一设 p_outlier = 0，漂移率随标签身份变化，a、t 和 z 跨身份共享。每次拟合采用四链，每链抽样 8,000 次，舍弃前 2,000 次。组层身份差 SPE_v 按同一次抽样的自我漂移率减陌生人漂移率计算。流程差为 Drop 减 Censor 的后验均值差。研究四另用截止时仍未越界的概率描述遗漏（Leng et al., 2026）。')
put(366,'研究三使用其中 G3–G8 的 Censor 结果，称为修正配置 C。六组共 65 份记录、16,900 个匹配试次，含 3,485 次遗漏。先对个人漂移率身份差的后验均值做组间检验，再直接比较组层后验差值。')
put(369,'这六组的 Censor 拟合在第6.3.1节和第7章中共用。第6.3.2和6.3.3节的模拟沿用历史参数，未以修正后的后验重新生成数据。')
put(371,f'八组匹配判断的遗漏率介于 6.7% 和 72.3% 之间。G1 的遗漏最多，截止计错与删除遗漏得到的自我漂移率分别为 {v.censor_mean[1]:+.2f} 和 {v.drop_mean[1]:+.2f}，相差 {v.delta[1]:.2f}。陌生人漂移率也改变了 {o.delta[1]:+.2f}。')
put(372,f'G1 的两项漂移率同向移动，在相减时大部分抵消。其 SPE_v 从 {s.censor_mean[1]:+.3f} 变为 {s.drop_mean[1]:+.3f}。G2 的 SPE_v 则从 {s.censor_mean[2]:+.3f} 变为 {s.drop_mean[2]:+.3f}。因此，即使两个条件的遗漏率都较高，身份差值对遗漏处理的敏感性也可能不同。')
put(373,'表6-1显示，八组中删除遗漏后的自我漂移率均高于截止计错，差值为 0.71–6.71。身份差值的变化为 0.007–0.542。两个拟合共享已响应试次，边际区间重叠与否只用于描述，不能作为处理方法间差异的显著性检验。')
put(374,'表6-1 两种遗漏处理下的自我漂移率与身份差值变化')
put(375,'注：方括号内为组层 95% 可信区间。重叠指两套自我漂移率区间有交集。两列变化量均为 Drop 减 Censor，基于未取整的后验均值计算。')
for g in range(1,9):
 w=v.loc[g];row(15,g,[f'G{g}',f'{w.new_om_pct:.1f}',pair(w,'censor'),pair(w,'drop'),f'{w.delta:+.2f}','是' if w.overlap else '否',f'{s.delta[g]:+.3f}'])
put(376,'G6 的遗漏率仅 6.7%，身份差值的变化却达到 0.491，接近 G2（图6-1）。不同组的练习量、刺激时长及反应窗同时变化，不能由这八个点确定通用的遗漏率阈值。')
put(376,p[376].text+'按同次后验抽样计算身份差后，截止计错时仅 G5、G7 的 95% 可信区间不含零，删除遗漏时则为 G2–G7。即使暂不解释起点变异诊断未达标的 G1、G3，G2、G4、G6 仍出现这种变化。区间是否包含零取决于采用的流程，不能据此判断哪种处理更准确。')
put(378,'图6-1 各组遗漏率与漂移率估计的变化')
put(379,'注：每点代表一组。上图为自我漂移率的变化，下图为自我与陌生人漂移率之差的变化，均按删除遗漏减截止计错计算。')
put(401,'6.3.4 多链收敛诊断与两种处理的参数对照')
put(402,'对八组两种处理分别检查链间一致性和有效样本量。每项要求四链迹线互不重复、秩归一化 R̂ 不超过 1.01、主体和尾部有效样本量（ESS）均不低于 400。')
put(403,f'表6-4汇总实测数据的诊断。两种漂移率、身份差、边界间距、非决策时间和起点共 96 个组层目标均达标。计入个体参数及层级分布参数后，{len(diag)} 项中有 {int(diag.ok.sum())} 项达标。收敛诊断不检验模型能否复现行为。')
put(403,p[403].text+'未达标的两项均为 Drop 下起点的组内标准差。G1 的 R̂ 为 1.0108，主体和尾部 ESS 为 278 和 242。G3 的尾部 ESS 为 313。两组结果需谨慎解释。排除这两组后，其余六组的自我漂移率仍均在删除遗漏后升高，身份差的变化仍小于自我漂移率的变化。')
put(404,'表6-4 两种遗漏处理下的多链诊断')
def extend(k,n):
 import copy
 while len(t[k].rows)<n:t[k]._tbl.append(copy.deepcopy(t[k].rows[-1]._tr))
extend(18,9);extend(19,9)
row(18,0,['组别及处理顺序','达标数 / 总数','最大 R̂','最小主体 ESS','最小尾部 ESS'])
row(19,0,['组','自我 C','自我 D','他人 C','他人 D','a C','a D','差 C','差 D','变化'])
for g in range(1,9):
 y=q[q.g==g].sort_values('method')
 row(18,g,[f'G{g}（计错、删除）','\n'.join(f'{r.passed}/{r.n}' for r in y.itertuples()),*[ '\n'.join(format(n,fmt) for n in y[col]) for col,fmt in [('maxR','.4f'),('minB','.0f'),('minT','.0f')]]])
 row(19,g,[f'G{g}',*[f'{val:.2f}' for val in [v.censor_mean[g],v.drop_mean[g],o.censor_mean[g],o.drop_mean[g],sub('a').censor_mean[g],sub('a').drop_mean[g],s.censor_mean[g],s.drop_mean[g],s.delta[g]]]])
put(405,'表6-4每组上行为截止计错，下行为删除遗漏。表6-5中，C 与 D 分别表示截止计错和删除遗漏，“差”为自我减陌生人漂移率，“变化”为两流程身份差之差。')
from docx.shared import Pt
for table in (t[18],t[19]):
 for rr in table.rows:
  for cc in rr.cells:
   for para in cc.paragraphs:
    pf=para.paragraph_format
    pf.space_before=Pt(0);pf.space_after=Pt(0);pf.line_spacing=Pt(14)
    for run in para.runs:run.font.size=Pt(9)
put(406,'表6-5 自我与陌生人漂移率、边界间距及漂移率身份差')
put(407,f'以 G7 为例，保留 3,120 个匹配试次并将遗漏计错时，SPE_v 为 {s.censor_mean[7]:.3f}。删除 678 次遗漏后，该值为 {s.drop_mean[7]:.3f}。这种比较反映同一批记录在两种分析规则下的变化，不能直接确定哪一项更接近真值。')
put(408,'与历史单链结果相比，G2 排除异常记录后，两种处理所得身份差的差距从 1.000 降至 0.542。G7 更换来源后从 0.152 降至 0.127。抽样方案和异常反应设置也可能影响对照，不能将全部变化归因于记录修正。各组诊断与区间见图6-5和图6-6。')
put(410,'图6-5 两种遗漏处理下各组的链间诊断与有效样本量')
put(411,'注：上图取各组各流程所检参数的最大 R̂，下图取主体与尾部 ESS 中的最小值。虚线分别表示 1.01 和 400。')
put(413,'图6-6 两种处理下的组层漂移率及身份差')
put(414,'注：点为后验均值，线段为 95% 可信区间。最下方为同次抽样的自我漂移率减陌生人漂移率。')
put(421,'同一批匹配试次中，将未作答编码为错误会向模型补入慢错误，删除遗漏则只保留截止前完成的判断。两种身份受影响程度相近时，漂移率相减可抵消部分变化，但这种抵消并不稳定。历史模拟中，Drop 对自我漂移率的误差较小，Censor 对漂移率身份差的误差较小。')
rep(643,'历史敏感性分析与模拟使用修正前输入，不宜将其数值直接外推至核对后的样本。','实测敏感性分析统一了异常反应设置，但模拟沿用历史参数，尚未在同一批模拟数据上加入正式截止似然进行比较。')
rep(720,'13 为跨条件预测及图表生成。','13 为跨条件预测及图表生成，14 为研究二实测复算。')
put(729,'研究二实测复算见 14/fit.py、audit.py、diagnose.py、compare.py 和 figures.py。基于 hcp4715/hddm 镜像，种子 42。G3–G8 截止计错复用目录 12 中输入逐字节相同的四链结果。研究四另用 EM 与 Laplace 近似。')
cell(4,2,3,'删除遗漏时自我漂移率较高，身份差变化因组而异')
cell(33,2,2,'实测自我漂移率变化 0.71–6.71，身份差变化 0.007–0.542')
cell(33,2,3,'实测差异不能判断偏倚或正式截止似然的优劣')
row(35,9,['G1 自我漂移率变化',f'Drop − Censor = {v.delta[1]:+.3f}','14/run01/comparison.csv','2026-12-27'],1)
row(35,12,['实测多链诊断',f'{int(diag.ok.sum())}/{len(diag)} 项达标','14/run01/diagnostic_summary.csv','2026-12-27'],1)
for i in [377,409,412]:
 el=p[i]._p.xpath('.//a:blip')[0]
 img=d/f'{i}.png'
 doc.part.related_parts[el.get(qn('r:embed'))]._blob=img.read_bytes()
 sh=next(x for x in doc.inline_shapes if x._inline.xpath('.//a:blip')[0].get(qn('r:embed'))==el.get(qn('r:embed')))
 w,H=Image.open(img).size;sh.height=int(sh.width*H/w)
assert len(doc.inline_shapes)==26 and len(t)==38
doc.save(f/'毕业论文_蔡振辛_初稿v5.10_修订稿_20261227.docx')
print('saved')
