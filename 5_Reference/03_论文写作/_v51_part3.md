# 第7章 研究四：新设计下的两阶段掩蔽模型与 SPE 的通道归因

## 7.1 研究问题与定位

研究一至研究三确定了三件事：短反应窗会把 SPE 压掉；遗漏率高时漂移率会被扭曲；六个设计点撑不起 GP 层。三点合起来给出一条约束：要谈 SPE 的参数归因，必须换一个反应窗足够长、遗漏可建模、复杂度受可识别性约束的设计。

本章使用的设计 v4.1 针对这三点做了修改：反应窗取 800／1200／1800 ms（旧程序口径下研究一给出的下限为 800 ms，新口径下掩蔽后可用窗口在全部单元上不低于 350 ms）；刺激时长取 33.3／83.3／150／250 ms 四个水平并与反应窗全交叉；练习量取 0／8／32／120 次四个被试间水平；每人 576 试次。模型改为两阶段掩蔽扩散（第 3.4 节）：刺激期内漂移率为 v，掩蔽期衰减为 ρ·v，遗漏用精确 deadline 似然处理。身份通过两个通道进入：漂移通道（beta_S、beta_ST）与判据通道（dz_S）。

本章回答两个问题。Q3（可识别性）：ρ 与新模型的其他参数，在这个设计下能否被数据识别？Q4（机制）：观测到的 SPE 应当归因到哪一个通道？它是单一成分还是双成分？

## 7.2 方法

### 7.2.1 被试

17 名被试（15 男、2 女；年龄 M = 22.5 岁，范围 20–25 岁；全部右利手），按练习量分为四组（P = 0：4 人；P = 8：5 人；P = 32：4 人；P = 120：4 人）。按预先登记的口径剔除抢按试次（RT < 200 ms）与偏离超过 1 帧的试次后，共 7,144 个有效响应试次（自我 3,619、他人 3,525）。

样本量为计划 55 人的阶段性结果（完成约 31%）。按 AIPE 口径，每组 13–16 人即可使端点量的标准误达到目标；但按「组间差异可确证」的检验力口径，每组需 33–37 人。因此本章所有涉及组层（P）比较的结果一律表述为趋势，不作确证结论。

### 7.2.2 设计与程序

程序采用 v4.1：`deadline = onset + W`，自刺激 onset 起全程采集按键；刺激呈现 T 毫秒后呈现 200 ms 掩蔽，掩蔽后为可反应期；按键即终止试次，故实际刺激呈现时长为 min(T, RT)。每人 576 个正式试次，分为 3 个 block（对应 W 的三个水平），每 block 为 4 个 T 水平 × 4 类刺激（自我／他人 × 匹配／不匹配）× 12 次重复 = 192 试次。每 block 开始前提示本组的反应窗长度。

该设计相对第一批数据的改进有三：一是反应窗全部高于截断阈值，避免研究一所示的可观测性问题；二是 T 与 W 全交叉，使 T 的主效应与 W 的边界效应可分离；三是掩蔽固定 200 ms，使「掩蔽期漂移是否衰减」成为一个结构明确的假设。

### 7.2.3 模型与估计

模型按第 3.4 节的式 (3-1) 至 (3-6) 设定：lin 参数化（漂移、边界、起点均为设计变量的线性函数，加性身份项），漂移的符号由匹配性决定，掩蔽期漂移为 ρ·d_stim（ρ ∈ [0, 3]）。

估计采用层级贝叶斯：群体分布为对角正态（各参数独立方差），超参以 EM 更新（E 步用 Laplace 近似求各被试众数，M 步闭式更新 μ 与 σ²），μ 与 log σ 带弱信息先验（SD = 2 与 1）。被试内自由参数为 8 个：d_ref、β_T、β_S、β_ST、a_ref、Δa、t0、dz_S；z_ratio 锚定在 0.50，不估计；β_P、β_SP 与 τ_P 因 P 为被试间因子，在逐组拟合中不可识别，不进入模型。比较两个模型：M-T1（ρ 自由，9 个参数）与 M-T3（ρ = 1，退化为单阶段，8 个参数）。

### 7.2.4 判据

判据分四层。第一层是可识别性：以超参 Hessian 是否正定判定，非正定即意味着群体方差不可解读、留一预测无效。第二层是预测：逐试次 ELPD（试次层 PSIS-LOO）配合 Pareto-k 诊断。第三层是绝对拟合：PPC 采用 12 项全局统计量与 4 个「身份 × 匹配」单元的 5 项统计量，以双侧 p_ppc 与 95% 预测区间的落入率判定（做法见第 3.5 节）。第四层是机制一致性：用「匹配 × 身份」的 2 × 2 分解、信号检测分解与「通道关闭」解析模拟，检验参数结论能否同时解释行为层的两个指标。

## 7.3 结果

### 7.3.1 行为层：SPE 存在，但量级偏小

17 名被试总正确率 0.786，反应时中位 692 ms（p10 475、p90 995）。自我条件正确率 0.818、他人 0.752，ΔACC = +0.067；自我条件反应时中位 671 ms、他人 704 ms，ΔRT = +33 ms（配对 t = 4.76，p = .0002，17/17 全为正向差）。描述统计汇总于表7-1。

分位差 ΔRT(q) = RT_他人(q) − RT_自我(q) 随分位增大而放大：p10 −5、p25 +18、p50 +33、p75 +47、p90 +37 ms。快反应端几乎无差异，慢反应端差异最大，至 p90 略有回落。这一形态说明自我优势主要作用于慢试次——与「判据放松使犹豫试次更易越过匹配边界」的解释一致（详见 7.3.4）。

表 7-1 第二批数据的描述统计（17 名被试，7,144 个响应试次）

| 指标 | 自我 | 他人 | 差异 | 检验 |
|---|---|---|---|---|
| 正确率 | 0.818 | 0.752 | +0.067 | 见 7.3.4 的 2 × 2 分解 |
| 反应时中位（ms） | 671 | 704 | +33 | t(16) = 4.76, p = .0002 |
| 分位差 p10（ms） | — | — | −5 | — |
| 分位差 p25（ms） | — | — | +18 | — |
| 分位差 p75（ms） | — | — | +47 | — |
| 分位差 p90（ms） | — | — | +37 | — |

注：ΔRT 与 ΔACC 均按「他人 − 自我」或「自我 − 他人」的正向优势定义，正值表示自我更快或更准。

SPE 的四种看法见图 7-1。边缘分布的重叠系数为 0.905，肉眼几乎看不出两条件分开——这是「总体分布位移相对个体差异较小」的正常形态，而非效应缺失；分位差、逐被试差与按练习量分组的图则显示效应稳定存在。

[[FIG:spe_channels]]

**图7-1 SPE 的四种看法：边缘分布、分位差、逐被试差与按练习量分组**

注：(A) 两条边缘反应时分布的重叠系数 0.905；(B) 分位差在 p25–p90 全部为正且量级随分位增大；(C) 17 名被试的差值中位全为正向，符号检验 p = 7.6 × 10⁻⁶；(D) 按练习量分组显示 P = 0 组效应最强，P ≥ 8 组衰减。

需要如实记录一个分布特征：有 4.9% 的试次反应时不超过 400 ms，其正确率仅 0.541，远低于 400 ms 以上试次的 0.798。该「快带」无法由模型复现（模型的非决策时间下界为 0.19–0.29 s），是本轮拟合的主要失配来源之一（见 7.3.3）。

### 7.3.2 可识别性：ρ 不可估，ρ = 1 可估

M-T1（ρ 自由，ρ ∈ [0, 3]）在四组中四组的超参 Hessian 均非正定（n_flipped = 1）；ρ 的点估计在 x 空间为 0.002–0.604，而标准误高达 1.40–21.45，即完全未识别。这意味着「掩蔽期漂移是否衰减」这一问题，在 17 人 × 576 试次的当前样本下无法回答，任何关于 ρ < 1 的推断都不可信。

需要强调，这一结果**不是「数据里没有信息」**。以真值直接计算似然的 oracle 检验显示，单人 576 试次在 ρ = 0.6 时的似然比已达 28.1（远超 χ²(1) = 3.84），ρ = 0.4 时更达 76.3，说明设计本身携带足够的信息；但自由拟合时该信息被 β_T 与 β_ST 之间的参数互换吸收（ρ 的点估计漂移，β_T 由真值 1.48 漂到 2.46、β_ST 由 +0.27 漂到 −1.02，而似然几乎不变）。因此在层级框架下，ρ 的问题属于**参数化正交性**，而不是样本量：补足 55 人只会缩窄组层区间，不会自动让 ρ 可估（详见 §9.5 与 §9.6 的处理方案）。

M-T3（ρ = 1）四组全部正定。逐试次 ELPD 为 −1688.8 ± 32.7、−1074.9 ± 52.4、−1667.7 ± 35.1、−1955.3 ± 35.9（组 1–4），p_loo/n 为 0.00145、0.00140、0.00173、0.00172，Pareto-k 全部为 0（汇总见表7-2）。

由于 M-T1 不可识别，**两模型之间的 ΔELPD 不可引用**。这一点必须在解释上严格区分：「M-T3 的 ELPD 更低」不能读作「M-T3 更好」，而应读作「M-T1 的参数根本没有被数据约束住，其 ELPD 没有意义」。这正是「可识别性先于模型比较」的纪律在本文的第二次执行（第一次是第 6 章的 GP 层）。

表 7-2 两阶段模型的可识别性与模型比较（四组，17 人）

| 组（P） | 人数 | M-T1 ELPD | M-T1 Hessian | M-T3 ELPD | M-T3 p_loo/n | M-T3 Pareto-k |
|---|---|---|---|---|---|---|
| 1（0） | 4 | −1639.2 ± 36.9 | 非正定（n_flipped = 1） | −1688.8 ± 32.7 | 0.00145 | 全 0 |
| 2（8） | 5 | −1042.0 ± 56.9 | 非正定（n_flipped = 1） | −1074.9 ± 52.4 | 0.00140 | 全 0 |
| 3（32） | 4 | −1665.2 ± 36.3 | 非正定（n_flipped = 1） | −1667.7 ± 35.1 | 0.00173 | 全 0 |
| 4（120） | 4 | −1958.6 ± 33.9 | 非正定（n_flipped = 1） | −1955.3 ± 35.9 | 0.00172 | 全 0 |

注：ELPD 为逐试次留一预测的对数似然，数值越接近 0 越好；但因各组人数与试次数不同，跨组的 ELPD 不可直接比较，只能在同一组内比较模型。M-T1 因 Hessian 非正定，其 ELPD 列仅作记录，不可引用。

### 7.3.3 拟合质量：反应时分布过散，正确率被高估

后验预测检验显示模型系统性地生成「更散」的反应时分布。17 名被试平均的「预测 − 观测」分位差为：p10 −99.3 ms、p25 −97.1 ms、p50 −48.3 ms、p75 +62.6 ms、p90 +184.5 ms（表7-3）。即模型预测的分布左端比数据快约 100 ms、右端比数据慢约 185 ms，而中位数只快约 48 ms。用相对离散度衡量，(p90 − p10)/p50 在预测中为 1.20–1.30，在观测中为 0.54–0.76，相差 1.7–2.2 倍。

表 7-3 后验预测检验的分位差（预测 − 观测，17 名被试平均）

| 分位 | p10 | p25 | p50 | p75 | p90 |
|---|---|---|---|---|---|
| 差值（ms） | −99.3 | −97.1 | −48.3 | +62.6 | +184.5 |
| 相对离散度（预测） | — | — | 1.20–1.30 | — | — |
| 相对离散度（观测） | — | — | 0.54–0.76 | — | — |

注：差值为「预测 − 观测」，由被试级后验抽样、按各自 576 试次重新仿真后聚合；相对离散度定义为 (p90 − p10)/p50。17 名被试中，p10 与 p90 的差值几乎全为负号与正号（前者预测偏快、后者预测偏慢），说明失配是**双侧过散**而非整体平移。

正确率则被系统性高估：模型预测 0.978／0.946／0.951，观测 0.932／0.891／0.888（组 1／2／3 的部分单元）。

为解释过散，本研究尝试三种修补并逐一记录结果。第一，给似然加「污染项」：以概率 λ 产生一个与证据无关的反应。窄窗版本在 3 名被试上给出 Δℓ = −12.9、+1.0、−10.9，几乎处处为负，说明污染项不是缺失成分。第二，把非决策时间的上界放开：结果 t0 迅速贴到上界（组 2 四名被试为 0.517–0.570，上界 0.60），决策时间被压缩到 0.15–0.35 s，模型仍未复现过散。第三，检查「快带」是否代表独立的猜测通道：结论是否定的，4.9% 的占比无法支撑 33 ms 的位移。

因此本章的绝对拟合结论只用于参数排序，不用于断言「模型正确」。这是本文的既定口径（第 3.6 节），也是研究三留下的同类问题的延续：模型在趋势与排序上可用，在分布形态上不可用。

### 7.3.4 SPE 的匹配专属性

把试次按「身份 × 是否匹配」拆成四格后，SPE 的结构发生质变。四格的池化反应时中位为：自我—匹配 643 ms、自我—非匹配 732 ms、他人—匹配 724 ms、他人—非匹配 750 ms。

- 匹配试次：ΔRT = +59.3 ± 10.6 ms（t = 5.59，p < .001；16/17 为正向）、ΔACC = +14.4 ± 3.4 个百分点（t = 4.21，p = .0007；14/17 为正向）。
- 非匹配试次：ΔRT = +16.3 ± 7.9 ms（t = 2.07，p = .055；10/17）、ΔACC = −0.9 ± 2.2 个百分点（t = −0.43，p = .67；8/17）。
- 交互：反应时交互 t = 4.40，p = .0004；正确率交互 t = 5.90，p < .0001。2 × 2 方差分析中身份主效应 F = 22.53（p = .0002）、匹配主效应 F = 28.11（p = .0001）、交互 F = 19.36（p = .0004）。

四格的池化统计与差异检验汇总于表7-4。

表 7-4 匹配 × 身份的 2 × 2 分解（池化反应时中位与逐被试差值）

| 单元格 | 反应时中位（ms） | 与同类型他人格的 ΔRT | 与同类型他人格的 ΔACC |
|---|---|---|---|
| 自我—匹配 | 643 | +59.3 ms | +14.4 个百分点 |
| 自我—非匹配 | 732 | +16.3 ms | −0.9 个百分点 |
| 他人—匹配 | 724 | — | — |
| 他人—非匹配 | 750 | — | — |

注：ΔRT 与 ΔACC 为自我格减去同类型（匹配／非匹配）的他人格，按逐被试差值再取均值，故与「池化中位之差」不必相等（个体权重与分布形状不同）。本文以逐被试差值作推断依据，池化中位仅作描述。

信号检测分解进一步指出这不是单纯的判据效应：命中率自我 0.862、他人 0.718；虚报率自我 0.230、他人 0.221。即虚报几乎不变而命中大幅提高。逐被试配对得 Δd′ = +0.50（t = 2.95，p = .0095；13/17 提高）、Δc = −0.29（t = −6.15，p < .0001；15/17 更宽松）。辨别力提高与判据放松同时存在，这是双成分解释的行为学基础（Green & Swets, 1966; Macmillan & Creelman, 2005）。

匹配专属性的结构见图 7-2。四个面板分别给出匹配／非匹配的 ΔRT、ΔACC、2 × 2 单元格均值与信号检测分解。

[[FIG:spe_interaction]]

**图7-2 SPE 的匹配专属性：自我优势只出现在匹配判断上（17 人）**

注：(A) 匹配试次 ΔRT = +59 ms（16/17 为正），非匹配仅 +16 ms；(B) 匹配试次 ΔACC = +14.4 个百分点（14/17），非匹配 −0.9 个百分点；(C) 2 × 2 单元格显示他人两条线近乎平行，自我在匹配格塌陷；(D) 信号检测分解：d′ 提高 0.50、判据 c 降低 0.29。

这一结果的意义需要强调：合并报告匹配与非匹配试次会把 +59 ms 的效应稀释为 +33 ms。文献中的「SPE 量级差异」至少有一部分来源于此——合并比例不同，读数就不同。这是「基准层」口径问题的具体体现，也是第 8 章重算时必须统一「只保留匹配判断试次」的原因。

### 7.3.5 参数层面的来源：判据通道而非漂移通道

四组拟合（M-T3）给出的身份通道参数为：beta_S = +0.275／+0.043／−0.152／−0.332（组 1–4，符号相反），dz_S = +0.007／+0.038／+0.032／+0.056（四组全为正，表7-5）。即漂移通道的方向在组间不稳定，而判据通道的方向稳定。

表 7-5 身份通道参数的组间比较（M-T3，四组）

| 组（P） | beta_S | dz_S | 漂移通道方向 | 判据通道方向 |
|---|---|---|---|---|
| 1（0） | +0.275 | +0.007 | 正 | 正 |
| 2（8） | +0.043 | +0.038 | 正（近零） | 正 |
| 3（32） | −0.152 | +0.032 | 负 | 正 |
| 4（120） | −0.332 | +0.056 | 负 | 正 |

为判断「SPE 到底来自哪个通道」，本研究在组 2 的组均值参数（d_ref = 1.187、beta_T = 3.428、beta_S = 0.043、beta_ST = −0.645、a_ref = 1.827、delta_a = −0.055、t0 = 0.555、dz_S = 0.038）上做解析模拟，逐个「关掉」通道，观察交互是否消失。结果见表 7-6。

表 7-6 通道关闭模拟：匹配／非匹配的自我优势（组 2 组均值参数）

| 条件 | 匹配 ΔRT | 非匹配 ΔRT | 匹配 ΔACC | 非匹配 ΔACC |
|---|---|---|---|---|
| 全部通道 | +19 ms | −18 ms | +0.054 | −0.038 |
| 关掉 dz_S（dz_S = 0） | −9 ms | +2 ms | +0.019 | +0.006 |
| 关掉 beta_S | +16 ms | −19 ms | — | — |
| 关掉 beta_ST | +19 ms | −15 ms | — | — |
| 全部关掉 | −10 ms | +1 ms | — | — |

结论明确：**匹配专属性由判据通道 dz_S 产生**。关掉 dz_S 后，自我—他人的差异在两个试次类型上都退到 ±10 ms 以内，交互消失；而关掉漂移通道几乎不改变交互。这与 7.3.4 的 d′ 结果需要并列理解：d′ 的提高说明存在真实的辨别力成分，但它在当前参数化下没有落到 beta_S 上（beta_S 组间反号），而是隐含在「匹配试次的正确率」与「判据偏移」的联合模式中。

这一「行为层有辨别力提升、参数层落在判据通道」的不一致，本身是一个可检验的问题。一种解释是：在当前参数化中，d′ 的提升被 z 的偏移与边界的组合吸收了，因为 z 偏移会同时改变命中率与虚报率，从而在特定边界位置下表现为 d′ 的净提升。另一种解释是模型族不足：缺少跨试次变异使「命中提高而虚报不变」无法由单一漂移率表达。7.3.6 的真值校准为后一种解释提供了间接证据。

### 7.3.6 真值校准：两通道无法同时命中实测的 RT 与 ACC

实测的 ΔRT/ΔACC 比（33 ms 对 6.7 个百分点）约为纯漂移通道所能产生的比值的两倍。解析扫描显示，当漂移参数由 0.148 增至 0.59 时，ΔRT 由 +12 ms 增至 +43 ms，但 ΔACC 同时由 +0.052 涨到 +0.158。

据此进行真值校准：在 beta_S 与 dz_S 的网格上搜索能同时命中（+33 ms, +0.067）的组合。结果是**不存在这样的组合**。最接近的点（beta_S = 0.30、dz_S = 0.02）给出 ΔRT +24 ms 但 ΔACC +0.119；而（0, 0.04）给出 ΔRT +21 ms 与 ΔACC +0.063，却在反应时上丢了效应。

这一「无解」本身是结论：**单靠这两个通道的模型族无法同时解释实测的反应时与正确率效应**。要弥合差距需要第三个自由度（如漂移的跨试次变异 sv，或非决策时间的变异 st0），而该自由度在当前设计下同样不可估——这与 7.3.2 的 ρ 问题同构：不是人不够，是参数化未正交化。

## 7.4 讨论

本章的结论有三层。

第一，**可识别性必须先于模型比较**。ρ 在四组中四组不可估；若仅凭拟合优度或 ΔELPD 就宣称「两阶段优于单阶段」，会得到一个无法复现的结论。这一教训在研究三（GP 层）中已经出现过一次，本章是第二次，说明它不是偶然，而是「设计分辨率—复杂度」关系的普遍表现。Kruschke（2013）主张以贝叶斯估计替代检验，其前提正是参数可被后验约束；当可识别性不足时，贝叶斯估计的区间只是先验的投影。

第二，**SPE 的量级问题有一半是模型问题**。实测的 RT/ACC 比不匹配任何单一通道的组合，说明「把 SPE 全部归因于漂移率」的经典假设不成立。这一结论对文献有直接含义：许多研究以 ΔRT 作为 SPE 的唯一指标，并据此推断漂移率差异；若真实结构是判据主导，则这些推断会系统性高估漂移成分。

第三，**匹配专属性把理论问题从「多少」变成「哪里」**。如果 SPE 只在自我被掩蔽且判断为匹配时出现，那么它就不是一个「自我加工全局更快」的全局优势，而更接近「自我标签提高了匹配证据的累积效率，同时把判据推向匹配」。这一解读与 d′ 加 c 的双成分结果一致，也与文献中「SPE 随试次组成变化」的零散观察一致（Golubickis & Macrae, 2021），但需要独立实验（例如系统操纵匹配／非匹配比例）才能确证。

此外，本章的方法学结论还有一条：**样本量与分辨率不是同一件事**。17 人的样本确实产生较宽的组层区间，但 ρ 的不可识别并不因人数增加而自动解决——单人 576 试次在真值处已携带足够信息（在 ρ = 0.6 时 oracle 似然比达 28.1），自由拟合时该信息被 beta_T 与 beta_ST 的参数互换吃掉。因此「补足 55 人」能改善组层精度，但不会自动使 ρ 可估；后者需要参数化层面的正交化处理。

# 第8章 研究五：跨研究基准与本项目的定位

## 8.1 研究目的

本章做三件事：把公开数据集重算到统一口径，给出 SPE 的跨研究分布；把本项目的读数放进该分布中定位；用条件反应函数与机制仿真检查「判据通道」的行为学旁证是否成立。

## 8.2 方法

**跨研究重算**。数据来自 SPE 数据库仓库的 51 个数据集目录（96 个清洗后的分片文件）。统一口径为：只保留匹配判断试次；只用正确且已反应的试次计算反应时；反应时修剪 150–3000 ms，并对每个「被试 × 身份」单元做 MAD 3.5 倍修剪；每个单元至少 5 个试次；身份取被匹配图形的标准化身份而非刺激标签。最终得到 92 个逻辑数据集、87 个可用（5 个因缺少身份变量或无自我单元被跳过）、8,634 个「被试 × 身份」单元。

这一口径本身就是研究结论的一部分：若不统一「只保留匹配试次」，则第 7 章所示的匹配专属性会被稀释；若不统一修剪规则，则长尾试次会不成比例地影响均值；若不统一身份变量，则刺激标签与身份会被混为一谈。数据库的元数据标准化为此提供了结构前提（Cai et al., in press），但「可分析子集」仍远小于「收录子集」，这一落差反映了原始研究的报告规范差异（刘宇 等, 2021）。

**本项目重算**。同一口径应用于本项目的 17 名被试（7,144 试次）；另对 87 名旧被试做展示性重算（不进基准，因设计与程序版本不同）。

**条件反应函数与仿真**。沿用旧数据的滑动窗口分析（匹配键反应比例随反应时窗口变化），并用 Euler–Maruyama 与 Stim-Coding 两套生成器做判据偏移的机制对照。Stim-Coding 生成器在四种起点偏移（z = 0.50／0.55／0.60／0.65）下仿真，用以检验「判据偏移 → 条件反应函数上移」的机制链条。

**练习效应**。从数据库中筛出含「练习／正式」双水平的数据集（13 个数据集、17 个「数据集 × 水平」），比较两水平的 SPE。

## 8.3 结果

### 8.3.1 跨研究分布：中位 75.9 ms，方向高度一致

陌生人对比的 71 个可算数据集给出：ΔRT 均值 79.0 ms、中位 75.9 ms、四分位距 45.8–103.2 ms、5%–95% 区间 0.4–192.1 ms、最小 −109.5 ms、最大 241.0 ms；95.8% 为正（表8-1）。ΔACC 中位 0.072、四分位距 0.029–0.124、92% 为正。三个负值数据集为 Hu_2023_psyarxiv_Exp3b（−109.5）、Wang_2016 Exp2（−36.9）、Wang_2016 Exp1（−19.9）。

表 8-1 跨研究分布摘要（陌生人对比，71 个可算数据集）

| 指标 | 均值 | 中位 | IQR | 5%–95% 区间 | 最小 | 最大 | 正值比例 |
|---|---|---|---|---|---|---|---|
| ΔRT（ms） | 79.0 | 75.9 | 45.8–103.2 | 0.4–192.1 | −109.5 | 241.0 | 95.8% |
| ΔACC | — | 0.072 | 0.029–0.124 | — | — | — | 92% |

分布形态见图 8-1 的 A 面板。点面积正比于被试数，可见大样本数据集集中在 50–100 ms 区间，而极端值多来自小样本数据集——这与抽样误差的预期一致，也提示「量级分歧」的一部分确实是抽样噪声。

[[FIG:spe_baseline]]

**图8-1 SPE 的跨研究分布与本项目的位置（71 个可算数据集）**

注：(A) 数据集级 ΔRT 排序散点（点面积正比于被试数），中位 75.9 ms，95.8% 为正；竖线依次为新模型真值（+8）、本项目 17 人（+33）、旧生成器（+221）。(B) 身份层级：亲密他人（42.8 ms）反而小于陌生人（75.9 ms）。(C) 旧 87 人：ΔRT 随 W 单调上升、超时率单调下降，是短窗口截断的直接证据。

### 8.3.2 身份梯度：亲密他人反而小于陌生人

按数据集级中位 ΔRT 排序：名人 77.7 ms（3 个数据集）、陌生人 75.9 ms（72）、非人对象 60.0 ms（9）、亲密他人 42.8 ms（50）、熟人 15.3 ms（2）。需注意这些计数为「数据集—身份对比」数，同一数据集可贡献多个身份对比，故总和大于 71。

这一结果不支持「亲密度越高、优势越大」的单调梯度，反而显示亲密他人的效应小于陌生人。可能的解释有三：一是任务差异，亲密他人条件多采用面孔或名字，陌生人条件多采用图形联结，材料不同导致基线不同；二是被试内设计的不同，亲密他人条件常与自我条件同组呈现，可能产生对比效应；三是发表偏倚，小效应研究更难发表，而「亲密他人」正是最容易被报告为零效应的条件。

现有元数据不足以分离这些因素，因此本研究只作描述，不作因果推断（表 8-2）。

表 8-2 身份层级的效应量（数据集级中位 ΔRT）

| 身份层级 | 数据集—对比数 | 中位 ΔRT（ms） | 与陌生人对比 |
|---|---|---|---|
| 名人 | 3 | 77.7 | 略高 |
| 陌生人 | 72 | 75.9 | 基准 |
| 非人对象 | 9 | 60.0 | 低 |
| 亲密他人 | 50 | 42.8 | 明显低 |
| 熟人 | 2 | 15.3 | 最低 |

注：计数为数据集—身份对比数，同一数据集可贡献多个对比，故合计大于 71。该表只作描述，不作因果解释。

### 8.3.3 本项目的位置：正确率典型，反应时偏小

本项目 17 人的 +33 ms 位于文献分布的第 18.3 百分位，ΔACC +0.067 位于第 46.5 百分位。即：正确率效应处于典型水平，反应时效应偏小。这与第 7 章的模型诊断一致——实测的 RT/ACC 比本身就不是「典型 SPE」的形状，而更接近「判据主导」的模式。

作为对照，生成侧的两个版本差异极大：旧版生成器（单阶段，SPE 写在漂移乘法里，自我 ×2.5、他人 ×0.6，理论漂移比 4.17 倍）给出 ΔRT 221 ms、ΔACC 0.258，分别位于第 98.6 与第 100 百分位；新模型真值（线性形状）给出 ΔRT 8 ms、ΔACC 0.054，分别位于第 7.0 与第 39.4 百分位。三者的对照说明：生成器的「像不像人」不取决于理论是否精致，而取决于真值参数是否落在文献分布内（表 8-3、图 8-2）。

表 8-3 三版生成的自我／他人分离度与文献位置

| 版本 | ΔRT（ms） | ΔACC | ΔRT 百分位 | ΔACC 百分位 |
|---|---|---|---|---|
| 旧生成器（漂移比 4.17 倍） | 221 | 0.258 | 98.6 | 100 |
| 新模型真值（线性形状） | 8 | 0.054 | 7.0 | 39.4 |
| 实测（17 人） | 33 | 0.067 | 18.3 | 46.5 |

[[FIG:old_vs_new]]

**图8-2 三版数据的自我／他人分离度**

注：左为旧生成器（自我 ×2.5、他人 ×0.6，实测漂移 2.54 与 0.73），中为新模型真值，右为实测 17 人。要点：图上的分离度不是生成模型好坏的判据，两个行为指标同时落在文献分布内才是。

### 8.3.4 旧 87 人：反应窗截断的直接证据

对 87 名旧被试按设计组重算（仅展示、不进基准），结果见表 8-4。ΔRT 与超时率都随 W 单调变化：W = 300 ms 时超时率高达 85.8%，ΔRT 仅 −3.3 ms；W = 1500 ms 时超时率 12.9%，ΔRT 达 +62.6 ms。

表 8-4 旧 87 人在不同反应窗下的 SPE 与超时率（展示性重算）

| 组 | W（ms，旧程序口径） | ΔRT（ms，他人 − 自我） | 超时率 |
|---|---|---|---|
| D1 | 300 | −3.3 | 85.8% |
| D2 | 600 | +9.7 | 74.0% |
| D3a | 600 | −16.0 | 67.0% |
| D4a | 600 | −0.7 | 57.8% |
| D3b | 800 | +17.8 | 35.9% |
| D4b | 800 | +21.9 | 34.6% |
| D5 | 1100 | +47.1 | 31.6% |
| D6 | 1500 | +62.6 | 12.9% |

注：W 为刺激与掩蔽结束后的反应窗口长度（旧程序口径）。同一 W 下 D3a 与 D3b、D4a 与 D4b 的差异来自被试样本不同，不作设计对比。

这张表是研究一的核心论据的独立复现：ΔRT 与超时率的单调关系在同一批被试、同一套口径下成立，因而不是统计巧合。它也是对文献中大量「零效应」报告的解释：在 W = 300 ms 条件下，85.8% 的试次根本无法反应，剩下的 14.2% 是「最快的那部分」，二者的差异自然被压缩到接近零。

### 8.3.5 条件反应函数与机制仿真

旧数据的滑动窗口分析显示，自我—他人的匹配键正确率差在约 234–780 ms 的反应时窗口内显著为正，峰值约 0.19（约 440 ms 处，图8-3）。峰值出现在中等反应时区间，说明自我优势既不在最快的反应上（那部分接近猜测），也不在最慢的反应上（那部分接近放弃）。

[[FIG:sliding_window]]

**图8-3 滑动窗口分析：匹配键的 SPE 正确率差随反应时窗口变化**

注：基于内部 88 人的匹配试次。正确率差在约 234–780 ms 窗口内显著为正，峰值约 0.19（约 440 ms）。该结论基于内部数据，不表述为「大规模跨研究发现」。

Stim-Coding 仿真在四种起点偏移下均可复现系统性的条件反应函数变化：起点越偏向「匹配」边界，自我侧在快反应端的正确率优势越明显。两套生成器（Euler–Maruyama 与 HDDM）的结论一致，说明「判据偏移 → 条件反应函数上移」的机制链条在仿真层面成立（图 8-4、图 8-5）。

[[FIG:stimcoding_crf]]

**图8-4 起点偏向（Stim-Coding）仿真的条件反应函数（双引擎）**

注：人为设定起点偏移（z = 0.50／0.55／0.60／0.65），用 Euler–Maruyama 与 HDDM 两套引擎仿真。偏向越大，自我侧早期（快反应）正确率优势越明显；两套引擎形态一致。

[[FIG:crf_overlay]]

**图8-5 模拟与实测条件反应函数的定量叠加对比**

注：(A) 实测条件反应函数（88 人，被试级 cluster bootstrap 95% CI）：自我条件的匹配键反应比例在各反应时分位箱均高于他人条件，差异在约 480 ms 处最大。(B) 仿真条件反应函数：四个起点偏移 × 两套引擎。(C) 差异曲线：仿真与实测在快反应端方向一致，慢反应端仿真差异偏小。

这一结果与第 7 章的 dz_S 结论相互印证：判据通道不仅能在参数层面解释匹配专属性，也能在行为层面产生可观测的条件反应函数变化。两条独立证据（参数层与现象层）指向同一机制，提高了结论的可信度；但它们都不是决定性的，因为条件反应函数同时受漂移、边界与起点影响（第 2.5.2 节所述）。

### 8.3.6 练习效应：可能放大而非削弱

13 个数据集、17 个「数据集 × 水平」中，有 5 个数据集同时具备练习与正式两个水平。其中 4 个的练习阶段 SPE 大于正式阶段（35.1 → 68.3 ms；17.1 → 24.5；−3.3 → 15.8；−119.2 → −49.1），1 个相反（106.5 → 92.1）。

样本太薄，只能作为「练习可能放大而非削弱 SPE」的描述性证据。这一方向与 7.3.1 的分组趋势（P = 0 组效应最强、P ≥ 8 组衰减）表面冲突，但两者的含义不同：数据库中的「练习水平」是同一批被试的练习阶段与正式阶段对比，而 7.3.1 的分组是不同被试的练习量差异。前者反映学习进程，后者反映个体与组间差异，因此在样本量不足时不应互相印证或互相否定。

## 8.4 讨论

本章的三点结论都指向同一个方向：**SPE 的大小是一个分布问题，不是一个点估计问题**。

文献中位 76 ms 与本项目的 33 ms 之间的差距，可以分解为三部分：一部分来自被试群体（本项目每组 4–5 人，样本小、区间宽）；一部分来自试次组成（本项目的匹配与非匹配比例与多数文献不同，而 SPE 恰恰是匹配专属的）；还有一部分来自模型归因（判据主导的模式使反应时效应偏小而正确率效应正常）。这三部分在单一研究中无法分离，但可以被显式登记——这正是「带口径的分布」的含义。

身份梯度的结果对理论提出了挑战。若自我优势是「自我表征的强度」的直接函数，则亲密他人应当介于自我与陌生人之间；而数据显示亲密他人的效应最小。三种可能解释（材料差异、设计对比效应、发表偏倚）都指向同一个方法学教训：**身份层级不是一个可控的自变量，而是一组混杂的操**纵**。** 未来的研究若要把「身份距离」作为连续变量建模，必须先统一材料与设计。

生成侧的对照给出了一个方法论提醒：旧版生成器之所以「看起来像有 SPE」，是因为它把漂移比开到了 4 倍以上，代价是正确率差达到 26 个百分点——这在真实数据中从未出现。新模型的真值虽然「看不出分离」，但它的 ΔRT 与 ΔACC 都落在文献分布的下半区，与实测更接近。用「图上分不分得开」判断生成器好坏是错的判据，正确的判据是「两个行为指标是否同时落在文献分布内」。

# 第9章 综合讨论

## 9.1 四层口径的统合

把五项研究的结论放在一起，可以看到它们分别锁住了四层口径中的一层（表 9-1）。

表 9-1 四层口径的统合

| 层 | 无口径时的后果 | 本研究的处理 | 关键证据 | 章节 |
|---|---|---|---|---|
| 设计 | 反应窗过短 ⇒ 慢试次被剪，SPE 被压缩或反号 | 旧口径 W ≥ 800 ms；新口径掩蔽后可用窗口 ≥ 350 ms | ΔRT 随 W 单调上升；超时率 85.8% → 12.9% | 第 4 章 |
| 似然 | 遗漏剔除 ⇒ 漂移率偏倚 | 带 deadline 的精确似然；遗漏率分三段管理 | 偏倚曲线；SPE_v 覆盖率 100% | 第 5 章 |
| 模型 | 复杂度失控 ⇒ 不可复现的「更好」 | 可识别性先行（ρ、GP 层、形状族） | Hessian 非正定；GP 恢复 0/40 | 第 6、7 章 |
| 基准 | 数字不可比 ⇒ 文献分歧 | 96 个数据集统一口径重算 | 中位 75.9 ms；本项目第 18.3 百分位 | 第 8 章 |

这张表是本文的核心贡献：它把「SPE 是多少」这个看似实证的问题，转化为「在什么口径下测得的 SPE」这个可操作的问题。更重要的是，四层之间不是「都重要」的并列关系，而是「缺一即失效」的串联关系——这正是本研究在章序上把「排雷」放在「读数」之前的原因。

## 9.2 双成分理论

匹配专属性与信号检测分解共同支持一个双成分解释：SPE = 证据累积加速（d′ 提高）+ 匹配判据放松（c 降低）。这一解释有三个可检验推论（表 9-2）。

表 9-2 双成分理论的三条推论与检验路径

| 推论 | 预测 | 当前证据 | 检验方式 |
|---|---|---|---|
| 一：匹配比例改变 SPE 量级 | 判据成分只在匹配试次兑现，故匹配比例越高、合并 SPE 越大 | 匹配 +59 ms 与非匹配 +16 ms 的分解 | 独立实验系统操纵匹配比例 |
| 二：场景决定 RT/ACC 比 | 判据主导场景（高练习、长刺激）RT 效应小而 ACC 效应大；漂移主导场景相反 | 7.3.6 的解析扫描：漂移只增时 ACC 涨幅更大 | 在多个 P 组间比较 RT/ACC 比 |
| 三：需要第三个自由度 | 两通道无法同时拟合 RT 与 ACC 效应 | 真值校准在网格上无解 | 引入 sv 或 st0 后重做校准 |

三条推论的共同点是：它们都把「SPE 有多大」转化为「SPE 的结构是什么」，从而使理论可以被证伪。例如推论一若被证否（操纵匹配比例后 SPE 不变），则「判据成分只在匹配试次兑现」的解释就需修正。

需要指出，双成分解释并不等同于「两个独立机制」。更可能的图景是：自我标签提高了匹配证据的累积效率（d′），而这一效率提升在接近边界的区域被放大为判据偏移（c）。在参数化上，这意味着 d′ 与 c 的变化应当由同一个潜在过程生成，而当前的「漂移通道 + 判据通道」双参数化只是对该过程的一阶近似——这也解释了 7.3.6 的「无解」：一阶近似无法同时命中两个端点。

## 9.3 方法论贡献

三点。

第一，**可识别性先行**。先问「这个参数能不能被这个设计估出来」，再问「它等于多少」。本研究在 ρ、GP 层、形状族三处重复了这一纪律，每次都以「不可裁定」作为有效结论。这一纪律的价值在于防止「拟合优度被误读为证据强度」：在模型比较中，一个更复杂的模型几乎总能拟合得更好，但若其参数不可识别，则改善没有意义（Pitt & Myung, 2002）。

第二，**基准化**。把单点数字改写为百分位，使跨研究比较成为可能。基准化的前提是统一口径：只保留匹配试次、统一修剪规则、统一身份变量。这三条看似技术性的规定，实际上决定了读数的可解释性。

第三，**反直觉的经验**。图的「分离度」不是生成模型好坏的判据，两个行为指标同时落在文献分布内才是。旧生成器在图上分离得极好，代价是正确率差达到 26 个百分点；这种「过度表达」在发表图表上很好看，在理论上却是错的。这一经验对计算建模的实践有普遍意义（Wilson & Collins, 2019; Bodner et al., 2021; Fogarty et al., 2022）。

## 9.4 与既有理论的关系

本研究的结果与三条既有理论线索既有呼应也有张力。

与「自我整合」理论（Sui & Humphreys, 2015）的呼应在于：自我优势不是某一通道的专门优势，而是整合效应的表现；本研究的双成分结构可以看作该理论在决策层面的具体化。张力在于：整合理论预期自我优势应当是「全局加速」，而本研究显示它高度依赖试次类型（匹配专属性），因此「整合」至少需要一个条件限定——整合的优势在需要确认一致性的判断上才充分兑现。

与「自我优先的注意网络」理论（Humphreys & Sui, 2016）的呼应在于：判据偏移可以被读作注意资源分配的前置效应；张力在于：注意网络解释通常预期自我条件在早期加工阶段就获得优势，而本研究的参数结果显示漂移通道的组间方向不稳定，这与「早期加速」的预期不完全一致。

与「任务设计调节自我优先」的近期主张（Golubickis & Macrae, 2021, 2023）高度一致：本研究以统一口径的跨研究分布与匹配专属性为这一主张提供了量化支撑，并把「任务设计」细化为四个可操作的口径层。

## 9.5 局限

**样本量**。研究四的 17 名被试是阶段样本，四组各 4–5 人，组层参数区间较宽。按 AIPE 口径每组需 13–16 人、总计 55 人，当前完成约 31%。在补足之前，组层比较只能作为趋势。需要强调的是：补足 55 人不能解决 ρ 的可识别性问题（第 7.4 节），后者需要参数化层面的处理。

**绝对拟合**。后验预测检验显示反应时过散、正确率高估，说明模型族本身有系统性失配。本研究已排除三种修补（污染项、t0 上界、快带猜测通道），下一步的方向是引入漂移的跨试次变异或非决策时间的变异。

**不可裁定的问题**。ρ 是否小于 1、形状族（指数／线性／Sigmoid／幂函数）哪一族正确、GP 层是否有价值，在当前设计下都不可裁定。补充分析显示，四族在当前设计上的行为层差异最大仅 8.8 ms（小于两个标准误 16 ms），外推到 T = 400 ms 也只有 17.7 ms，因此「加一个 T 档」是不划算的；这三个问题应作为「设计分辨率边界」写入限制，而不是继续加复杂度。

**身份层级**。本研究的模型只覆盖自我与陌生人两格；数据库结果显示亲密他人的效应反而小于陌生人，提示身份不是一个单调维度。未来需要把「身份距离」作为连续变量建模，而不是分成四格。

**试次类型的系统操纵**。匹配专属性目前是从现有数据的事后分解中得到的。要确证它，需要独立实验系统操纵匹配与非匹配比例，并检验 SPE 是否随之变化。

**测量可靠性**。本研究报告的是群体层面的效应，未评估个体差异层面的可靠性。文献已指出稳健的认知任务未必产生可靠的个体差异（Hedge et al., 2018），因此本研究的结论不宜直接用于个体差异研究。

## 9.6 未来方向

四个方向按优先级排列。第一，补足样本至 55 人，并同步引入参数正交化（固定 beta_ST 或加先验），使 ρ 成为可估量；第二，引入跨试次变异（sv、st0）以修复反应时过散，并以模型比较检验其增量价值；第三，设计独立实验操纵匹配比例，检验双成分理论的第一条推论；第四，把身份距离作为连续变量，检验「亲密他人效应更小」是否为材料与设计的混杂产物。

# 第10章 结论

## 10.1 主要结论

本文以「SPE 到底有多大」为起点，最终给出的是一个方法论答案：SPE 的可观测值与参数归因由设计、似然、模型与基准四层口径共同决定。

用 88 名（重算 87 名）被试的旧数据，本文证明短反应窗会把 SPE 压到零甚至反号：W 由 300 ms 增至 1500 ms，ΔRT 由 −3.3 ms 升至 +62.6 ms，超时率由 85.8% 降至 12.9%。这一条足以解释文献中大量看似矛盾的零效应报告。

用 17 名被试的新数据与新模型，本文证明在锁好的口径下，SPE 存在于正确率（+0.067）与反应时（+33 ms）两个指标，但它的结构不是「自我加工全局更快」，而是**匹配专属的判据放松加上有限的辨别力提高**：匹配试次 ΔRT +59.3 ms、ΔACC +14.4 个百分点，非匹配试次效应消失；判据通道 dz_S 四组全正，漂移通道 beta_S 组间反号。

用 87 个可用数据集的统一重算，本文证明本项目的读数位于文献分布的第 18.3 与第 46.5 百分位，即正确率效应典型、反应时效应偏小；并证明亲密他人的效应反而小于陌生人，对身份梯度假设提出质疑。

## 10.2 创新点

第一，提出并操作化「四层口径」框架，把 SPE 的量级分歧从「谁对谁错」转化为「在什么口径下测得」，并给出每层的量化边界（W ≥ 800 ms；遗漏率 10%／35% 两档；六个设计点的复杂度上限）。

第二，把「可识别性先行」作为建模纪律并三处重复执行，证明在当前设计下 ρ、GP 层与形状族均不可裁定；这一负面结论本身构成对「加复杂度即改进」这一默认假设的否定。

第三，发现 SPE 的匹配专属性，并用信号检测分解、参数通道与解析模拟三条证据定位到判据通道，把理论问题从「多少」转为「哪里」，并提出三条可检验推论。

第四，建立统一口径的跨研究基准，给出 87 个数据集、8,634 个单元的分布与百分位刻度，使单个研究的读数获得可比较的坐标。

## 10.3 展望

方法上，本文给出的三条可复用结论是：反应窗不应低于可观测阈值（旧口径 800 ms，新口径需保证掩蔽后可用窗口不少于 350 ms）；遗漏应以带截止时间的精确似然处理，遗漏率超过约 15% 时剔除与删失都会扭曲漂移率；模型复杂度必须由可识别性约束，不可裁定的参数应写入「设计分辨率边界」，而不是继续比较拟合优度。

理论上，本文把 SPE 从单点数字改写为「带口径的分布 + 双成分结构」。下一步的工作是补足样本、引入跨试次变异以修复过散，并用独立实验操纵匹配比例来确证匹配专属性。若这三步完成，SPE 的研究将从「报告一个数」转向「报告一个带坐标的结构」，跨研究的累积才有可能。

# 参考文献

胡传鹏, 王非, 宋梦迪, 隋洁, 彭凯平. (2016). 心理学研究中的可重复性问题: 从危机到契机. 心理科学进展, 24(9), 1504–1518.

刘逸康, 胡传鹏. (2023). 证据积累模型的行为与认知神经证据. 科学通报, 69(8), 1068–1081.

刘宇, 陈树铨, 樊富珉, 邸新, 范会勇, 封春亮, ... 胡传鹏. (2021). 开放式荟萃分析的规范化报告. 中国科学: 生命科学, 51(6), 764–778.

温佳慧. (2025). 实验设计的维度与空间：以自我匹配任务为例 [硕士学位论文]. 南京师范大学.

赵加伟, 夏涛, 胡传鹏. (2024). 心理学研究中预注册的现状、挑战与建议. 心理科学进展, 32(5), 715–727.

Bodner, K., Brimacombe, C., Chenery, E. S., Greiner, A., McLeod, A. M., Penk, S. R., & Vargas Soto, J. S. (2021). Ten simple rules for tackling your first mathematical models: A guide for graduate students by graduate students. PLoS Computational Biology, 17(1), e1008539.

Bogacz, R., Wagenmakers, E.-J., Forstmann, B. U., & Nieuwenhuis, S. (2010). The neural basis of the speed–accuracy tradeoff. Trends in Neurosciences, 33(1), 10–16.

Brainard, D. H. (1997). The psychophysics toolbox. Spatial Vision, 10(4), 433–436.

Brown, S. D., & Heathcote, A. (2008). The simplest complete model of choice response time: Linear ballistic accumulation. Cognitive Psychology, 57(3), 153–178.

Cai, Z., Wang, Q., Liu, Z., Sui, J., & Hu, C.-P. (in press). The self-prioritization effect database with standardized meta-data.

Constable, M. D., Rajsic, J., Welsh, T. N., & Pratt, J. (2019). It is not in the details: Self-related shapes are rapidly classified but their features are not better remembered. Memory & Cognition, 47(6), 1145–1157.

Cumming, G. (2014). The new statistics: Why and how. Psychological Science, 25(1), 7–29.

Cumming, G., & Finch, S. (2005). Inference by eye: Confidence intervals and how to read pictures of data. American Psychologist, 60(2), 170–180.

Cunningham, S. J., Turk, D. J., Macdonald, L. M., & Macrae, C. N. (2008). Yours or mine? Ownership and memory. Consciousness and Cognition, 17(1), 312–318.

Dalmaso, M., Castelli, L., & Galfano, G. (2019). Self-related shapes can hold the eyes. Quarterly Journal of Experimental Psychology, 72(9), 2249–2260.

Donkin, C., Brown, S., Heathcote, A., & Wagenmakers, E.-J. (2011). Diffusion versus linear ballistic accumulation: Different models but the same conclusions about psychological processes? Psychonomic Bulletin & Review, 18(1), 61–69.

Dutilh, G., Krypotos, A.-M., & Wagenmakers, E.-J. (2011). Task-related versus stimulus-specific practice: A diffusion model account. Experimental Psychology, 58(6), 434–442.

Enock, F., Sui, J., Hewstone, M., & Humphreys, G. W. (2018). Self and team prioritisation effects in perceptual matching: Evidence for a shared representation. Acta Psychologica, 182, 107–118.

Enock, F. E., Hewstone, M. R., Lockwood, P. L., & Sui, J. (2020). Overlap in processing advantages for minimal ingroups and the self. Scientific Reports, 10, 18933.

Fogarty, L., Ammar, M., Holding, T., Powell, A., & Kandler, A. (2022). Ten simple rules for principled simulation modelling. PLoS Computational Biology, 18(3), e1009917.

Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian data analysis (3rd ed.). CRC Press.

Gelman, A., & Rubin, D. B. (1992). Inference from iterative simulation using multiple sequences. Statistical Science, 7(4), 457–472.

Golubickis, M., & Macrae, C. N. (2021). Judging me and you: Task design modulates self-prioritization. Acta Psychologica, 218, 103350.

Golubickis, M., & Macrae, C. N. (2023). Self-prioritization reconsidered: Scrutinizing three claims. Perspectives on Psychological Science, 18(4), 876–886.

Green, D. M., & Swets, J. A. (1966). Signal detection theory and psychophysics. Wiley.

Heathcote, A., Brown, S., & Mewhort, D. J. K. (2002). Quantile maximum likelihood estimation of response time distributions. Psychonomic Bulletin & Review, 9(2), 394–401.

Hedge, C., Powell, G., & Sumner, P. (2018). The reliability paradox: Why robust cognitive tasks do not produce reliable individual differences. Behavior Research Methods, 50(3), 1166–1186.

Heitz, R. P. (2014). The speed-accuracy tradeoff: History, physiology, methodology, and behavior. Frontiers in Neuroscience, 8, 150.

Hu, C.-P., Lan, Y., Macrae, C. N., & Sui, J. (2020). Good me bad me: Prioritization of the good self during perceptual decision-making. Collabra: Psychology, 6(1), 20.

Humphreys, G. W., & Sui, J. (2016). Attentional control and the self: The self-attention network (SAN). Cognitive Neuroscience, 7(1–4), 5–17.

Kass, R. E., & Raftery, A. E. (1995). Bayes factors. Journal of the American Statistical Association, 90(430), 773–795.

Kruschke, J. K. (2013). Bayesian estimation supersedes the t test. Journal of Experimental Psychology: General, 142(2), 573–603.

Kruschke, J. K., & Liddell, T. M. (2018). The Bayesian new statistics: Hypothesis testing, estimation, meta-analysis, and power analysis from a Bayesian perspective. Psychonomic Bulletin & Review, 25(1), 178–206.

Lakens, D. (2013). Calculating and reporting effect sizes to facilitate cumulative science: A practical primer for t-tests and ANOVAs. Frontiers in Psychology, 4, 863.

Leng, X., Fengler, A., Shenhav, A., & Frank, M. J. (2026). The perils of omitting omissions when modelling evidence accumulation. PLoS Computational Biology, 22(8), e1014667.

Luce, R. D. (1986). Response times: Their role in inferring elementary mental organization. Oxford University Press.

Macmillan, N. A., & Creelman, C. D. (2005). Detection theory: A user's guide (2nd ed.). Lawrence Erlbaum.

Matzke, D., & Wagenmakers, E.-J. (2009). Psychological interpretation of the ex-Gaussian and shifted Wald parameters: A diffusion model analysis. Psychonomic Bulletin & Review, 16(5), 798–817.

Maxwell, S. E., Kelley, K., & Rausch, J. R. (2008). Sample size planning for statistical power and accuracy in parameter estimation. Annual Review of Psychology, 59, 537–563.

Myung, I. J. (2003). Tutorial on maximum likelihood estimation. Journal of Mathematical Psychology, 47(1), 90–100.

Myung, J. I., Cavagnaro, D. R., & Pitt, M. A. (2013). A tutorial on adaptive design optimization. Journal of Mathematical Psychology, 57(3), 53–67.

Open Science Collaboration. (2015). Estimating the reproducibility of psychological science. Science, 349(6251), aac4716.

Pitt, M. A., & Myung, I. J. (2002). When a good fit can be bad. Trends in Cognitive Sciences, 6(10), 421–425.

Rasmussen, C. E., & Williams, C. K. I. (2006). Gaussian processes for machine learning. MIT Press.

Ratcliff, R. (1978). A theory of memory retrieval. Psychological Review, 85(2), 59–108.

Ratcliff, R., & McKoon, G. (2008). The diffusion decision model: Theory and data for two-choice decision tasks. Neural Computation, 20(4), 873–922.

Rouder, J. N., Morey, R. D., Speckman, P. L., & Province, J. M. (2012). Default Bayes factors for ANOVA designs. Journal of Mathematical Psychology, 56(5), 356–374.

Rouder, J. N., Speckman, P. L., Sun, D., Morey, R. D., & Iverson, G. (2009). Bayesian t tests for accepting and rejecting the null hypothesis. Psychonomic Bulletin & Review, 16(2), 225–237.

Schulz, E., Speekenbrink, M., & Krause, A. (2018). A tutorial on Gaussian process regression: Modelling, exploring, and exploiting functions. Journal of Mathematical Psychology, 85, 1–16.

Simmons, J. P., Nelson, L. D., & Simonsohn, U. (2011). False-positive psychology: Undisclosed flexibility in data collection and analysis allows presenting anything as significant. Psychological Science, 22(11), 1359–1366.

Sui, J., He, X., & Humphreys, G. W. (2012). Perceptual effects of social salience: Evidence from self-prioritization effects on perceptual matching. Journal of Experimental Psychology: Human Perception and Performance, 38(5), 1105–1117.

Sui, J., & Humphreys, G. W. (2015). The integrative self: How self-reference integrates perception and memory. Trends in Cognitive Sciences, 19(12), 719–728.

Tran, N. H., van Maanen, L., Heathcote, A., & Matzke, D. (2021). Systematic parameter reviews in cognitive modeling: Towards a robust and cumulative characterization of psychological processes in the diffusion decision model. Frontiers in Psychology, 11, 608287.

Vehtari, A., Gelman, A., & Gabry, J. (2017). Practical Bayesian model evaluation using leave-one-out cross-validation and WAIC. Statistics and Computing, 27(5), 1413–1432.

Voss, A., Rothermund, K., & Voss, J. (2004). Interpreting the parameters of the diffusion model: An empirical validation. Memory & Cognition, 32(7), 1206–1220.

Wagenmakers, E.-J. (2007). A practical solution to the pervasive problems of p values. Psychonomic Bulletin & Review, 14(5), 779–804.

Wiecki, T. V., Sofer, I., & Frank, M. J. (2013). HDDM: Hierarchical Bayesian estimation of the drift-diffusion model in Python. Frontiers in Neuroinformatics, 7, 14.

Wilson, R. C., & Collins, A. G. E. (2019). Ten simple rules for the computational modeling of behavioral data. eLife, 8, e49547.

# 附录A　关键数字锁定表

本附录给出全文统计量的唯一来源登记（节选）。凡正文引用的数值，均可在本表找到对应脚本或产物；同一统计量若有多个口径（A／B／C），以表中标注为准。

表 A-1 关键数字锁定表（节选）

| 编号 | 统计量 | 数值 | 来源脚本／产物 | 运行日期 |
|---|---|---|---|---|
| S01 | 行为层 SPE_RT ANOVA（8 单元） | F(7, 80) = 2.792, p = .012, η² = .196 | 3_Figures/ANOVA/tables/anova_spe_rt.csv | 2026-05-08 |
| S02 | 行为层 SPE_ACC ANOVA（8 单元） | F(7, 80) = 1.489, p = .183 | 同上（anova_spe_acc.csv） | 2026-05-08 |
| S03 | 行为层 SPE_RT ANOVA（6 单元） | F(5, 59) = 3.096, p = .015, η² = .208 | ANOVA/run_spe_anova_freeze_20260902.py | 2026-09-02 |
| S04 | 参数层 SPE_v ANOVA（配置 A） | F(5, 59) = 2.948, p = .019, η² = .200, BF₁₀ = 2.83／3.29 | Basic_Hypothesis/SPE_BF_Analysis_Report.md | 2026-09-02 |
| S05 | 参数层 SPE_v ANOVA（配置 C） | F(5, 59) = 1.717, p = .145, η² = .127, BF₁₀ = 1.03／0.82 | 重跑与数据库更新说明_20260913.md | 2026-09-13 |
| S06 | SPE_v 稳健子集（G5–G8） | F(3, 40) = 0.975, p = .414 | 同上 | 2026-09-02 |
| S07 | 线性回归（SPE_v ~ P + T + W） | R² = .051, BF₁₀ = 0.73 | 同上 | 2026-09-02 |
| S08 | 遗漏率（8 条件） | 72.3／52.0／36.6／35.4／9.8／6.7／13.4／13.7 % | Omission_Sensitivity/data_summary.csv | 2026-06-01 |
| S09 | G1 的 Δv_self（Censor − Drop） | +6.81（95% CI 不重叠） | Omission_Sensitivity/sensitivity_comparison.csv | 2026-06-01 |
| S10 | 参数恢复（配置 C） | v_self 偏倚 −0.75（Censor）、SPE_v 覆盖率 100% | TenRules_Revision_20260912/param_recovery_refit/ | 2026-09-13 |
| S11 | 遗漏率—偏倚曲线 | 5%–63% 八水平；ΔSPE_v ≤ 0.26 | TenRules_Revision_20260912/param_recovery/ | 2026-09-12 |
| S12 | 收敛诊断（配置 C） | R̂ ≤ 1.000、ESS ≥ 9,439 | fit_diag_G3G8 与 refit 产物 | 2026-09-13 |
| S13 | Sigmoid 校准（配置 C） | α₁ = 0.153, β₁ = −0.631, RMSE = 0.704 | GP_Sigmoid_Frozen6/step4_* | 2026-09-13 |
| S14 | LOCV（6 折） | v_self r = −.10；v_stranger r = +.80 | 同上（locv_metrics） | 2026-09-13 |
| S15 | 模型比较聚合 RMSE | 1.135／1.232／1.269／8.535 | TenRules_Revision_20260912/model_comparison/ | 2026-09-12 |
| S16 | 模型恢复对角率 | .575／.000／.675／.000 | 同上（model_recovery_confusion_prob.csv） | 2026-09-12 |
| S17 | PPC 覆盖率（配置 C） | .111／.111／.056／.000／.389 | TenRules_Revision_20260912/refit/ppc_refit_coverage.csv | 2026-09-13 |
| S18 | 研究四行为层 | ΔRT +33 ms（t = 4.76）、ΔACC +0.067 | 2_Data/Real_Data/New_Design/_pipeline/ | 2026-10-26 |
| S19 | 研究四匹配专属性 | 匹配 +59.3 ms／+14.4 pt；交互 t = 4.40／5.90 | 3_Figures/_real_check/fig_spe_interaction.png | 2026-10-26 |
| S20 | 研究四可识别性 | M-T1 四组 Hessian 非正定；M-T3 ELPD 四组稳定 | stage8_group_{1..4}.json | 2026-10-26 |
| S21 | 跨研究基准 | 71 数据集；中位 75.9 ms；95.8% 为正 | _spe_baseline_load.py | 2026-10-27 |
| S22 | 身份层级 | 名人 77.7／陌生人 75.9／非人 60.0／亲密 42.8／熟人 15.3 | 同上 | 2026-10-27 |
| S23 | 旧 87 人 W 截断 | ΔRT −3.3 → +62.6；超时率 85.8% → 12.9% | 同上（展示性重算） | 2026-10-27 |

# 附录B　脚本与可复现性说明

本研究的全部统计与建模结果由以下脚本产出（随机种子固定、路径自动推导、仿真器唯一）。

行为与参数检验：1_Code/Python_for_Check/Basic_Hypothesis/BF_freeze_20260902.py；1_Code/Python_for_Check/ANOVA/run_spe_anova_freeze_20260902.py

HDDM 拟合与参数提取：1_Code/Python_HDDM/step2_hddm_fit.py；1_Code/Python_for_Check/Omission/{prepare_data.py, run_censor_fit.py, run_drop_fit.py, analyze_sensitivity.py}

Sigmoid + GP 建模：1_Code/Python_HDDM/GP+Sigmoid/run_frozen6_20260902.py

十条规则修订包（参数恢复、PPC、模型比较、模型恢复、图集）：1_Code/Python_for_Check/TenRules_Revision_20260912/{sim_utils.py, fit_one_hddm.py, param_recovery_frozen6.py, ppc_frozen6.py, model_comparison_frozen6.py, make_thesis_v3_figures.py}

研究四（新设计）：1_Code/DDM_Core/{twophase.py, likelihood.py, hier.py}；1_Code/Experiment/{stage8_run.py, read_formal_data.py}；1_Code/AutoRA_SPE/spe_timing_convention.py（两代 W 口径换算）

研究五（跨研究基准）：1_Code/Python_for_Check/_spe_baseline_load.py；1_Code/AutoRA_SPE/...（数据库重算与 CRF 分析）

示意图与图版生成：1_Code/Python_for_Check/ThesisV5_20261101/_make_schematic.py；5_Reference/03_论文写作/_build_docx_v5.py

运行环境：Python 3.x + numpy／pandas／scipy／scikit-learn／matplotlib；HDDM 拟合在 Docker 镜像 hcp4715/hddm 中执行（MCMC 3,000 draws、500 burn-in；Censor 方案 p_outlier = 0，Drop 方案 p_outlier = 0.05）；研究四的层级拟合为自研实现（EM + Laplace，4 链 × 8,000 draws、2,000 burn-in）。

数据与图分别存放于 2_Data/ 与 3_Figures/；论文数据与代码在正式发表前将上传至 OSF／GitHub。

# 附录C　计算建模十条规则对照

本研究以 Wilson 与 Collins（2019）的十条规则组织验证链，并按 Bodner 等（2021）的建议补充了「模型可识别性」与「仿真器自洽」两项。对照见表 C-1。

表 C-1 本文对计算建模十条规则的落实

| 序号 | 规则要点 | 本文对应做法 | 结果或产物位置 |
|---|---|---|---|
| 1 | 设计好实验 | 8 组设计空间 + 新设计 4 × 4 × 3 交叉；行为层效应先被非建模方法检出 | 表 3-1、表 3-2、表 4-1 |
| 2 | 设计好模型 | 四候选模型正式比较；明确 t 与 z 不建立理论映射 | 表 6-2、图 6-3 |
| 3 | 仿真理解模型 | 双引擎仿真（Euler–Maruyama 与 Stim-Coding）；OPN 训练数据仿真 | 图 5-7、图 8-4 |
| 4 | 拟合参数 | 层级贝叶斯 + 差分进化全局优化；多链收敛诊断 | 表 5-4、表 6-1 |
| 5 | 参数恢复 | 已知真值的仿真恢复 + 遗漏率—偏倚曲线 | 表 5-2、表 5-3 |
| 6 | 模型比较与恢复 | 四模型 LOCV 比较 + 混淆矩阵 | 表 6-2、表 6-3 |
| 7 | 验证获胜模型 | 后验预测检验（被试水平后验、200 次抽样） | 表 6-4、图 6-4 至图 6-6 |
| 8 | 分析获胜模型 | 潜变量分析（SPE_v、边界的反应窗效应、通道参数） | 表 6-1、表 7-5 |
| 9 | 报告结果 | 数字锁定表；负结果与伪影如实报告 | 附录 A、第 5.3.1 节 |
| 10 | 下一步与预测新情境 | 候选设计点；补足样本后的留出被试验证计划 | 图 6-7、第 9.6 节 |

# 附录D　符号与缩略语

表 D-1 主要符号与缩略语

| 符号／缩略语 | 含义 |
|---|---|
| SPE | 自我优势效应（self-prioritization effect） |
| SMT | 自我—他人匹配任务（self-matching task） |
| P | 练习试次数量（设计空间的练习维度） |
| T | 刺激呈现时长 |
| W | 反应窗；旧程序为刺激与掩蔽结束后的窗口，新程序为自 onset 起的截止时长 |
| M | 总可用时间（M = T + W，旧程序口径） |
| v | 漂移率（drift rate） |
| a | 边界间距（boundary separation） |
| z / z_ratio | 起点／起点占边界的比例 |
| t0 | 非决策时间 |
| ρ | 掩蔽期漂移衰减系数（两阶段模型） |
| DDM | 漂移扩散模型（drift diffusion model） |
| LBA | 线性弹道累积模型（linear ballistic accumulation） |
| HDDM | 层级贝叶斯 DDM（hierarchical Bayesian estimation of DDM） |
| GP | 高斯过程（Gaussian process） |
| ELPD | 期望对数点预测密度（expected log pointwise predictive density） |
| LOO / LOCV | 留一法／留一条件交叉验证 |
| PPC | 后验预测检验（posterior predictive check） |
| CRF | 条件反应函数（conditional response function） |
| SDT | 信号检测论（signal detection theory） |
| d′ / c | 辨别力／判据 |
| AIPE | 参数估计精度（accuracy in parameter estimation） |
| ESS | 有效样本量（effective sample size） |
| MCMC | 马尔可夫链蒙特卡洛 |
| RMSE | 均方根误差 |
| OPN | 省略概率网络（omission probability network） |

# 致谢

（致谢内容待补：感谢导师胡传鹏教授的指导；感谢课题组温佳慧等同学在数据采集与前期工作中的贡献；感谢参与实验的所有被试；感谢学院与评审专家。致谢正文将在提交前补写完整。）
