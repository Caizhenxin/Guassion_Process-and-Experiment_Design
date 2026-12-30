# 研究一 · 练习过程与正式 SPE

打开 [图文报告](研究一_练习与正式SPE.html)。这是独立探索分析，未改动原始数据、旧 ANN 工程或论文。报告嵌入四张图，单文件可离线阅读。oof_local.csv 含本机匿名序号及个人级结果，仅限本地复核。

## 从头复跑

在当前目录执行，生成物会覆盖同名结果。Python 3.14.3，pandas 2.3.3，NumPy 2.4.3，SciPy 1.17.1，statsmodels 0.14.6，matplotlib 3.10.8，另需 threadpoolctl、Pillow 和 Windows 微软雅黑。

    python -X utf8 predict.py > run.log
    python -X utf8 extra.py > extra.log
    python -X utf8 figures.py
    python -X utf8 report.py

前两项都会导入 study.py，重新读取并核查 2_Data/Real_Data/New_Design/Condition* 的 CSV，结果确定。两种随机种子 20261228（区间）、4312（预测置换），反馈顺序置换用 516。实验反馈规则取自 1_Code/Experiment/exp_matlab/Exp_Design_Formal.m 第 811–829 行。按顺序拼接源文件的 SHA256 为 35d727179bb21b5de6893db5fd52dbaddc0cb7df3968bb7d72df4636ec48ee42。报告的解读针对本次快照，数据改变后需要重新核查文字。

## 读表

- M=1 匹配，0 非匹配，2 匹配减非匹配，反馈表中 −1 为合并。S=1 自我，0 陌生人。P=−1 表示有额外练习的 41 人。响应以文字标签定义身份。M 从正确键及按键映射推回并用图形联结交叉检查。
- success 为按原始反馈规则获正确反馈的百分比，仅用于练习。omit 为全部原始试次遗漏率。rt 为全部有效作答中位数，crt 只用正确反应，单位 ms。acc 是有效作答正确率，rightall 为清洗后含遗漏的正确率，respond 为报告匹配的百分比。除 RT 和遗漏差均用自我减陌生人。audit.csv 的 missing 为清洗前遗漏数，clean 包括清洗后遗漏，responses 包括有效错误。
- curves.csv 按人先算差值再平均。stranger 和 self 取本段两种身份都有观测的同一批人。pooled.csv 为试次池化对照。overall.csv 汇总跨全部配对的整体表现。change.csv 的 first/last 只保留首末均可计算者。slope.csv 用每人每种配对的试次值对 log₂(出现序号) 回归，至少 3 个有效点，再比较逐人斜率。这里 RT 斜率基于逐次毫秒值，和分段中位数检验不同。置信区间是逐人重抽 5000 次，非同时区间。p_t 是单个双侧 t 检验。变化的 24 个核心比较、45 个探索斜率比较分别 Holm 校正。
- all8 为全部练习者前 8 次，P8/P32/P120 分别表示各组，common32 是长两组的前 32 次。short_curve 每 8 次分段，long_curve 每 20 次分段。P120_early 与 P120_half 分别关注前 32 次及全程两半。短组一格常仅有一次试次，区间仅描述。
- feedback.csv 为原始转移，反馈顺序按同一人的同一配对连接。feedback_paired.csv 为个人内同配对差，within_pair_phase 更限制在同一人的相同练习三等份内。短序列中要求同一阶段出现不同反馈会引入选择和负相关，不按这些差值推断学习。feedback_shuffle.csv 在 32 次组每 16 次、120 次组每 40 次内按人及配对随机重排序列 4900 次，排除跨段转移。lo/hi 是打乱参考分布分位数，p 为围绕打乱均值的双侧探索量，未作多重校正。反馈本身没有随机化。
- consistency.csv 为练习各配对奇偶次或正式区块内同配对奇偶次差值的相关，未作 Spearman–Brown 校正。formal.csv 是正式阶段描述。coverage.csv 是可用配对人数与原始相关，其中 mean_formal 按全部相应被试计算。
- prediction.csv 包含同组均值、全体均值和四类岭回归验证。level 使用同种判断的 rt、acc、omit、success 四个差值；same 只用同类指标（crt 对应 rt，rightall 对应 acc）；change 仅使用后半减前半；growth 合并水平与变化。训练组内去均值并用训练折总体残差均方根标准化，截距按 P 组分别估计，系数跨组共享。损失为训练均方误差加系数平方和。通过线性平滑矩阵同时计算每一个留人折和每一组置换，强制对角为零。grand_rmse 和 group_rmse 都排除本人。gain 为组均值误差减模型误差，relativeR2 为相对组均值的均方误差改善比例。对 8 个核心比较做 Holm 校正，其他结果用于敏感性检查。first32 的 29 人是练习至少 32 次者。表中 full 含全部 41 人，P120 只用 13 人。预测阶段只预测群体中个体的正式差值，未用正式表现筛选个体。oof_local.csv 允许跨 36 种组合复算主要误差。

## 后续研究边界

试次反馈不等于内隐联结强度。早段已经包含 60 秒联结学习。不能用组间练习量差异代替纵向轨迹，也不能用选择性响应的 RT 差直接证明形成速度。下一阶段可先用同样的试次和反馈结构做机制恢复，再判断能否区分起始联结、学习速率和偏向。
