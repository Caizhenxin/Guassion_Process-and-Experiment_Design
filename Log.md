﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿﻿# 版本更新日志

---

## v0.50 (2026-12-12) 论文全部实质性结果统一为29人（v5.6）

**责任人**：蔡振辛

### 交付
- 以v5.5为底稿生成 `5_Reference/05_交付件/毕业论文_蔡振辛_初稿v5.6_图版_20261212.docx`；v5.4/v5.5均保留。
- 删除原§8.5阶段样本敏感性、附录S24及相关正文交叉引用；论文摘要、行为、模型、PPC、图表与结论全部使用29人主分析（8/6/8/7；13,541响应试次）。
- 修正 `_v54_truth_calibrate_29.py` 的17人残留注释与损失尺度，按29人目标重算：最优点 `β_S=0, dz_S=0.04`，可接近p50与ΔACC，但低估p75，论文收口为“RT分位形状失配”。
- 按29人重绘 `6_Workbench/Overview/01_研究逻辑/研究流程图.png/svg`，并同步工作台与参数索引中的现行状态。

### 溯源与验证
- 新增 `4_Reports/论文v5.6_29人统一口径来源核对_20261212.md`，列明章节、代码、JSON与图路径。
- 最终件SHA-256：`1749DD76F9812C84927B71F43E63D04FA8103EC589D82557ADC328AA35C3F45D`；5,437,549 bytes。
- Word字段刷新后为98页；98页PNG与9张联系表全部生成，改动页按原尺寸复核，无缺页、裁切或明显版面断裂。
- 结构检查：26图、38个表格对象、73篇参考文献；0批注、0修订、0待写占位；正文中`17名/17人/17/17/7,144/阶段样本/17×576/S24`残留均为0。

---

## v0.49 (2026-12-12) 论文 29 人主分析收口（v5.5）

**责任人**：蔡振辛

### 交付
- 以 v5.4 为底稿生成 `5_Reference/05_交付件/毕业论文_蔡振辛_初稿v5.5_图版_20261212.docx`，未覆盖 v5.4 原件。
- 主结果、摘要、表8/表9主结果与结论统一为29人主分析（8/6/8/7）；17人仅保留为明确标注的阶段样本/敏感性分析。
- 修正摘要残留“17 × 576”，补入 v54_29 分析脚本与结果目录到附录B。
- 重绘图8-2：标题与A/B面板统计从29人 JSON 动态计算，不再硬编码17人值。
- 新增并嵌入图9-2的29人版本 `_real_check/fig_spe_old_vs_new_v54.png`；不再嵌入 `fig_spe_old_vs_new_v53.png`。

### 溯源与验证
- 新增 `4_Reports/论文v5.5_29人主分析来源核对_20261212.md`，逐项列章节、代码、JSON与图路径。
- v5.5最终件SHA-256：`75E98C1EBC89EE52E1D1707BABCB81D8E087A358233D9256C5A2E9BFDCF02A5E`。
- Word字段刷新后为100页；100页PNG全部生成，9张联系表逐页检查，无缺页、裁切、重叠或表格断裂。
- 结构检查：26图、38个表格对象、73篇参考文献；0批注、0修订、0待写占位、0个“17 × 576”。

---

## v0.48 (2026-12-09) Agent 工作系统组会交付与自动化复核

**责任人**：蔡振辛

### 新增
- `6_Workbench/Agent_Workflow/docs/完整搭建与使用指南.md`：从八步搭建、组件职责、真实案例、Eval、Taste、自动化、权限边界到成熟度的完整说明。
- `6_Workbench/Agent_Workflow/presentation/组会技术分享.html`：17 页单文件 16:9 演示稿，含讲者备注、键盘导航、全屏、帮助层与打印样式。
- `Agent_Workflow/README.md` 补充主交付入口与完整目录树。

### 验证与修正
- 逐页检查 17 页的换行、遮挡与版式；验证方向键、Home/End、N 备注层和帮助层。
- 静态检查：17 个 slide、无重复 HTML id、无外部资源依赖、打印样式存在；文档内 14 个相对链接全部存在。
- 复核两条 Automation；计划时间、ACTIVE 状态和仅草稿权限保持不变，路径统一为 `6_Workbench`。

### 边界
- 未修改正式论文、代码、数据或答辩成品。
- Eval 仍为 10 个开发案例的同模型 smoke，不构成 D-004 晋级或生产可靠性证明。
- 29 人 M-T3 正式口径仍在等待机主决定；`85.8%` 正式文稿修订仍需针对具体文件授权。

---

## v0.47 (2026-12-03) M-T3 续算完成与关机结果审核

**责任人**：蔡振辛

### 运行
- M-T3 continuation 于 2026-12-03 00:01:04 完成 4/4；00:04:00 自动关机守护确认结果齐全并发起 300 s 关机倒计时，随后正常关机。
- G4 总 EM=60、step=9.14e-5，严格收敛。
- G1/G2/G3 均追加 96 轮（总 EM=108），step=0.003696/0.003280/0.006673，达到上限但未达 `1e-4`。

### 结果
- 最终点含先验 Hessian 与纯似然 Hessian 均为 **4/4 正定**。
- G2 纯似然 min eig 从 Phase A 的 −0.150 变为最终 +0.101。
- G1–G3 最后 20 轮参数变化约为最终 SE 的 4%–9%，可描述为数值平台/慢漂移，不能称严格收敛。
- 全部 fallback=0、subject Hessian flips=0、nonfinite=0，`max|θ|` 均 <5.04。
- 新增 `4_Reports/Stage8_MT3_续算结果_20261203.md` 与自动关机守护。

---

## v0.46 (2026-12-02) M-T3 完成自动关机守护

**责任人**：蔡振辛

### 新增
- `1_Code/Experiment/auto_shutdown_stage8_mt3.py`：保持系统唤醒；四组结果与汇总完成后发起 5 min 非强制关机；06:00 硬截止兜底。
- 隐藏计划任务 `DSH_stage8_auto_shutdown`：直接 `pythonw.exe`，不产生 cmd 窗口；作业面板 id `stage8_auto_shutdown`。

### 安全边界
- 不使用 `shutdown /f`；有未保存程序时 Windows 可以阻止关机。
- 每轮 EM 已原子落盘；取消关机使用 `shutdown /a`。
- 当前运行状态：G4 完成；G1/G2/G3 继续，G2 已到 96 轮上限并进入收尾。

---

## v0.45 (2026-12-02) 导师汇报底稿与续算状态核验

**责任人**：蔡振辛

### 新增
- `4_Reports/导师汇报_项目整体进展_20261202.md`：按研究思路演化、假设、设计与模型方法、结果清单、可/不可主张边界、汇报顺序整理。
- `4_Reports/导师汇报_一页版_20261202.md`：会前快速浏览与导师拍板事项。

### 假设确认
- H1–H6 的实质内容不变；改变的是全局判据（可估→可读→可比）、H4 拆分、H5/H6 操作化，以及“预测”由核心目标降为边界讨论。

### 运行核验
- M-T3 continuation 没有整体断线：父进程与 G1/G2/G3 worker 存活；G4 已正常完成，因此只剩三个计算进程。
- G4：总 EM=60、step=9.14e-5、纯似然 min eig=1.18、fallback=0、subject flips=0。
- 截至 18:07，G1/G2/G3 分别追加 49/50/49 轮，step 约 0.0068/0.0059/0.0065；96 轮上限可能不足，需在到顶后决定延长或把收敛慢作为边界结果。

---

## v0.44 (2026-12-02) M-T3 热启动续算与周期 cmd 闪窗修复

**责任人**：蔡振辛

### 修复
- 确认周期性黑色 cmd 闪窗来自已完成的 `DSH_stage8_phase_a_watch`：触发器每 1 分钟以交互式 `cmd.exe` 启动看板，8/8 完成后每次读取状态即退出。
- 已停用该计划任务；`Next Run Time=N/A`、`Status=Disabled`，`watch.log` 不再增长。
- 旧 `DSH_stage8` / `DSH_stage8_watch` 是一次性触发器，不是分钟级闪窗来源。

### M-T3 continuation
- `hier.hier_fit` 支持向量 `log_sigma_init` 与逐轮 callback，可从已保存 `modes/mu/log_sigma` 热启动。
- 新增 `1_Code/Experiment/stage8_phase_a_continue_mt3.py`：仅续算四条 M-T3；每轮原子写检查点；父进程、worker 均有锁；崩溃后从最近一轮恢复。
- 新增隐藏任务 `DSH_stage8_mt3_continue`：由 `pythonw.exe` 直接启动，worker 使用 `CREATE_NO_WINDOW`，不经过 `cmd.exe`；每 5 分钟只负责掉线恢复。
- 新增 `check_stage8_phase_a_continue.py` 8/8；`check_stage8_run.py` 43/43；一致性自检全过。

### 启动
- 2026-12-02 12:12:57 启动；四个 M-T3 worker 同时运行。
- 目标 `step<1e-4`，最多追加 96 轮；不重算 M-T1，不运行 LOO/ELPD/PPC。
- 看板：`2_Data/Real_Data/New_Design/_pipeline/stage8_phase_a_mt3_continue/status.html`。

---

## v0.43 (2026-11-30) Stage 8 Phase A 完成与结果审计

**责任人**：蔡振辛

### 运行
- 29 人 Phase A 在 19:32:52–21:53:02 完成，8/8 任务 `returncode=0`，墙钟约 2 h 20 min；无输入拒绝、无 LOO/PPC。
- checkpoint、逐任务 group JSON 与最终合并结果的 `fit/hyper/seconds` 核心字段一致。

### 审核结论
- 8 个拟合均停在 `n_em=12`，最后 step 0.0151–0.0540，均未达到 `1e-4`，不能视为最终收敛。
- 官方含先验 Hessian 仅 G2 M-T1 非正定；用同一 `modes/covs` 去掉先验后，M-T1 四组全部非正定，M-T3 仅 G2 非正定（min −0.150）。
- M-T1 的 `ρ` 四组点估计 2.75–2.84，29 个被试众数中 27 个 >2.65，贴近上界 3；正式口径停止 M-T1 LOO/ELPD。
- M-T3 暂只算门控初过，G2 依赖先验曲率；EM 未收敛前不作最终参数或模型比较。

### 交付
- 新增 `4_Reports/Stage8_PhaseA_结果审核_20261130.md`。
- 新增 `1_Code/Experiment/exp_Check/audit_stage8_phase_a_results.py`，可重复检查结构、EM 收敛、含先验/纯似然 Hessian 与 M-T1 `ρ`。

---

## v0.42 (2026-11-30) Stage 8 Phase A 专用监控与掉线自愈

**责任人**：蔡振辛

### 新增
- `1_Code/Experiment/stage8_phase_a_watch.py`：29 人 fit-only 专用网页/文本/作业面板监控；从 group JSON 读完成与 Hessian，从主控及 Python 子进程读存活、累计 CPU 和周期 CPU 增量。
- `1_Code/Experiment/_stage8_phase_a_watch.cmd`：注册为 Task Scheduler `DSH_stage8_phase_a_watch`，每 30 s 刷新，主控消失时按冷却与次数上限自动恢复。
- `1_Code/Experiment/_stage8_phase_a_launch.cmd`：固定 `--resume` 的人工/自动恢复入口；启动前检查主控 PID，两个脚本均为 CRLF。
- `1_Code/Experiment/exp_Check/check_stage8_phase_a_watch.py`：8 项看板与健康逻辑测试。

### 加固
- `stage8_phase_a.py` 发布 `orchestrator.json`、记录 worker PID，并增加 OS 单例锁；重复编排器会被拒绝，进程退出后锁自动释放。
- launcher 重复调用时识别已存活主控并跳过；测试中实际验证了跳过路径。
- 看板明确标注“LOO/ELPD/PPC 未运行”，不把 Hessian 完成写成完整模型比较。

### 运行与验证
- 作业面板 id：`stage8_phase_a`；网页：`2_Data/Real_Data/New_Design/_pipeline/stage8_phase_a/status.html`。
- 实跑观察：主控 PID 60636 存活，7 个 worker 每轮各增加约 40 s CPU；组 4 M-T3 已完成，`n_flipped=0`、`eig_min=2.72`、`max|θ|=4.77`。
- `check_stage8_phase_a.py` 7/7、`check_stage8_phase_a_watch.py` 8/8、`py_compile` 全过；计划任务至少一次独立拉起监控进程并写出新快照。

---

## v0.41 (2026-11-30) Stage 8 formal-lite 执行层与 Phase A

**责任人**：蔡振辛

### 代码与口径
- `stage8_run.py`：增加 `--models` 与 `--fit-only`；analytic 成为 CLI 默认 Hessian；批处理保护改为非零退出；成本预估加入 n_x 与 w22 实测校准。
- `stage8_run.py`：新增 `--p-between-neutral`，组内令 `β_P=β_SP=0`，避免固定 P 偏移被 `d_ref` 吸收。
- PPC 与 LOO 解耦：`--n-ppc` 只控制 PPC；M-T1 PPC 明确拒绝，因现有 sampler 仍是单阶段 M-T3。
- `run_pipeline.py`：增加 `--allow-large` 透传；formal profile 启用 P 组内中性化。
- 新增 `1_Code/Experiment/stage8_phase_a.py`：29 人主分析样本按 8 个 group×model worker 运行 fit-only。

### 验证
- `check_stage8_run.py` 43/43。
- `check_stage8_phase_a.py` 6/6。
- `check_run_pipeline.py` 14/14。
- 合成 M-T3 fit-only 实跑通过；没有误触发 PPC/LOO/ELPD。

### 运行
- 2026-11-30 19:32 启动真实 Phase A，PID 60636。
- 29 人：8/6/8/7；配置 `n_em=12,n_x=81,n_draws=50,analytic,p-between-neutral,n_ppc=0,fit-only`。
- 运行状态：`2_Data/Real_Data/New_Design/_pipeline/stage8_phase_a/status.json`。

---

## v0.40 (2026-11-30) Overview 审校、P/T/W 依据与模型谱系重构

**责任人**：蔡振辛

### 内容
- 新增 `6_Workbench/Overview/01_研究逻辑/P_T_W_选点依据_20261130.md`：区分文献先例、理论形式、帧量化/识别性约束与项目经验证据；确认 Sui et al. (2012) 的 100 ms SMT 锚点、Falbén et al. (2020) 的短呈现与漂移作用、Palestro et al. (2018) 的时间要求/收缩边界依据。
- 新增 `6_Workbench/Overview/审校记录_20261130.md`：记录 T/W 精确值、P=0 语义、55/29/22 样本口径、85.8% 与 72.3% 区分、G2 符号、8 参数措辞、数据资产表行数和模型谱系问题。
- `6_Workbench/Overview/index.html`：页二将单一谱系链重构为“行为层函数族 → DDM 局部线性编码 → 漂移时间形状（M-T1/M-T2/M-T3 曲线）”三层，加入公式、状态和样本口径；页一/三同步校正旧待确认项。
- `研究流程图.svg/.png` 与说明同步：T=33.33/83.33/149.99/249.98 ms，W=799.98/1199.9/1799.9 ms；模型结果标为 22 人 quick，29 人主分析待重拟合；旧三处待确认改为口径校正。
- 研究问题、路径、代码地图、参数表、工作流、进度看板、里程碑和数据资产清单同步；旧 11-16/11-17 快照加历史标识，项目内待办清单明确为非权威。

### 验证
- `python -X utf8 _交接/_tools/一致性.py` 全过。
- HTML 本地引用 5/5 存在、无重复 id；SVG 27/27 节点；JSON 可解析；`git diff --check` 无空白错误。
- `研究流程图.png` 按 5375×3500 重生成并目检；页二在 1600 px 与 760/800 px 下检查布局与换行。

### 边界
- 29 人 Stage 8 未重拟合；current model readout remains 22-person quick.

---

## v0.39 (2026-11-30) 根目录过程文件归档与 `.gitignore` 清理

**责任人**：蔡振辛

### 归档
- 五个 `_qa_render_v53_*` 目录迁入 `archive/process_20261130/qa_render/`：398 个文件、168,286,321 bytes。
- 根 `_scratch/` 的九个旧子目录迁入 `archive/process_20261130/scratch_subdirs/`：155 个文件、21,726,186 bytes。
- `.trae-html-share-packages/` 迁入 `share_packages/`；根 `_stage8_out/` 迁入 `stage8_state/`。
- 9 个 `.ipynb_checkpoints/`、`__pycache__/` 缓存目录迁入 `generated_caches/`（29 个文件）；170 个已跟踪 `.log` 迁入 `generated_logs/`。
- 本轮共归档 757 个文件、199,164,296 bytes。
- 新增 `archive/process_20261130/README.md` 与 `manifest.csv`，记录原路径、归档路径、文件数、大小和最新时间。
- `5_Reference/08_工作流/数据快速筛查SOP.md` 中 `_attic_20261024/` 的唯一旧引用已同步到归档路径。
- 用 `git rm --cached` 移出 250 个 Git 跟踪条目；没有删除其本地归档副本。

### 保留原位
- `.venv/`、`.venv-manim/`：本地运行环境，移动会破坏解释器路径。
- `.trae-html-share-packages/`：含 Git 跟踪的分享包。
- `_stage8_out/`：含已跟踪的锁与 manifest。
- `_交接/`：当前交接、纪律与自检工具。
- `_scratch/` 根层脚本与日志：仍被 `Log.md`、README、工作流和审计报告引用。

### `.gitignore`
- 新增忽略 `/.venv/`、`/.uploads/`、`/.trae-html-share-packages/`、`/_qa_render_*/`、`/_stage8_demo/`、`/_stage8_out/`、`/_交接/`、`/archive/`。
- 新增全局忽略 `*.pyc`、`*.log`、`.ipynb_checkpoints/`；`__pycache__/` 原有规则继续生效。

### 验证
- 迁移前后目录文件数与字节数逐项一致。
- 五个 QA 目录在迁移前无源码或文档引用；`_scratch` 九个旧子目录中仅 `_attic_20261024` 有一条文档引用，已更新。
- Git 状态中不再跟踪 QA、分享包、根 Stage 8 状态、缓存、日志、归档区和 `_交接`；论文/源码/数据/图表未被移出索引。

---

## v0.38 (2026-11-30) 论文 v5.3 收尾：补齐第 4 章表题、目录标题并完成 95 页版式验收

**责任人**：蔡振辛

### 修改
- `5_Reference/03_论文写作/_v53_正文.md`：补齐第 4 章 `表 4-2`–`表 4-8` 的题注与正文引用；修正第 3 章两批数据句的嵌套括号与人数表述。
- `5_Reference/03_论文写作/_build_docx_v5.py`：在目录域前加入“目录”一级标题。
- 重新生成 `5_Reference/05_交付件/毕业论文_蔡振辛_初稿v5.3_图版_20261129.docx`，并用 Word 更新目录、页码域。

### 验证
- 正文自检：11 章；26 幅图、35 个编号正文表，图表均被正文引用；73 条参考文献均被引用；无残留 `[[FIG:...]]`。
- Word 统计：95 页、56,712 词。DOCX 压缩结构正常，无批注、无修订痕迹；26 幅内嵌图，38 个表格对象（含附录 3 表）。
- 版式验收：用 Word 导出 PDF，150 dpi 渲染 95 页；8 张批次联系表全部检查，52、59、62、78 页高图密度页另看原页；未发现空白页、缺字、越界、重叠或表格断裂。
- 目录标题修正前后像素比对：仅第 9–12 页变化，其余 91 页完全一致；新目录页已含“目录”标题，页码连续。

### 结论与边界
- v5.3 的正文、图表编号、目录和交接链路已完成；上一版 DOCX 已保存到 `5_Reference/05_交付件/_历史版本/毕业论文_蔡振辛_初稿v5.3_图版_20261129_构建前.docx`。
- 第 8 章模型结果仍基于 17 名阶段样本；29 名主分析样本尚未重新拟合。正文已明确标注该差异，不能用版式完成替代结果重跑。
- 封面完成时间与答辩时间仍为“2027年（待定）”，需作者按学校安排填写。

---

## v0.37 (2026-11-28) 新增正式样本量章草案：AIPE、G*Power 与 BFDA 三口径对照

**责任人**：蔡振辛

### 新增
- `5_Reference/03_论文写作/论文_样本量章_正式草案_20261128.md`：可直接并入学位论文的样本量专章草案。

### 结论
- 明确 AIPE 的估计精度口径：`n=ceil((SD/目标SE)^2)`；旧 18 人预试得到 16/11/15/13、合计 55 名可分析被试，模拟得到 57。
- 用当前 22 人规则主分析重估为 20/3/5/8、合计 36；剔除 `G3_S1` 的 21 人敏感性口径为 20/3/4/8、合计 35。均标为事后校准，不替代预试定编。
- 按 `ANOVA: Repeated measures, within–between interaction` 复算 P×Self：`g=4, m=2, r=.80, ε=1`，80% 检验力下，`f_D=.244` 约需 188 名可分析被试，`f_D=.30` 约需 128 名。
- BayesFactor 0.9.12-4.7 固定样本模拟采用默认 JZS/Cauchy `rscaleFixed=.707`、`BF10≥3`：`f_D=.244` 约需 432–448 名，`f_D=.30` 约需 272 名才能达到 80% 证据命中概率。
- SPE Database 目前适合作为基线效应、练习前后变化幅度与先验敏感性的经验锚点；因缺少本实验 4 个固定 P 水平，不能直接充当 P×Self 交互的单一先验。

### 下一步
- 用户锁定主分析 21/22 人口径后，替换本章“候选 N”措辞，并将定稿章并入论文方法部分。

---

## v0.36 (2026-11-27) 自测全量体检：补回被删 fixture、钉住 D120 口径、项目管理页同步 11-24

**责任人**：蔡振辛

### 修复
- `1_Code/Experiment/exp_matlab/exp_group1_subject1.txt`：从 git blob `216a402` 恢复（142,171 B，
  与 `1_Code/Experiment/_scratch_real_v48/` 同名配对文件 SHA256 一致）。该文件在 `0906fd5`
  （2026-10-21，一条 `docs(stage9)` 提交）被删，而 `EXP_data_group1_1.csv` 仍被追踪。
- `1_Code/Experiment/exp_Check/check_intake.py`：C1 增加「CSV 与 txt 必须成对」的前置校验，
  缺配套样本时打 ❌ 并继续，不再在 `check()` 之前抛 `FileNotFoundError`（此前表现为**零输出 + 退出码 1**，
  整套 15 项一项没跑）。C1 判据改为「硬项为空 + 判 REVIEW + `n_practice=0`」，把 D120 口径变更钉成测试。
- `1_Code/Experiment/intake.py`：模块 docstring 的练习段口径 `max(4, P)` 同步为 `P`，与 D120 代码一致。

### 结论
- `check_intake.py` 自 2026-10-21 起即失效，**失效持续一个月无人发现**（不在例行路径上，且崩在打印之前）。
- 恢复后暴露的第二层问题不是代码回归而是**判据过期**：D120 把练习段从 `max(4, P)` 改为 `P`，
  组 1（P=0）零练习因此变合规，该场从 `EXCLUDE` 变 `REVIEW`、硬项清空。

### 验证
- `check_intake.py` 15/15 通过；负向测试（抽掉配套 txt）正确打 ❌ 且不抛异常。
- `check_stage8_run.py` 37/37、`check_stage8_health.py` 27/27、`check_dz_S.py` 全过；
  `check_read_formal_data.py` 31/31、`check_stage6_report.py` 22/22、`check_run_pipeline.py` 14/14、
  `check_pilot_ready.py` 9/9、`check_consent_pack.py` 28/28。`check_6e_latency.py` 需入参，本轮未跑。
- `6_Workbench/Overview/index.html` 同步 11-24 口径：43 原始 / 41 可入 / 22 规则主分析 / 21 推荐 /
  19 敏感性 / 2 剔除；G3_S1 单列可疑（待拍板）；三处报告级缺陷；四件未闭合。标签页 1/2/3 均已对齐，
  `<section>`/`<div>`/`<table>` 标签配平（3/256/16），中文完好。

### 下一步
- 待用户拍板：主分析 22 人还是 21 人（剔除 G3_S1）；授权后修三处报告级缺陷、统一 `beta_P` 默认值，
  再跑 M-T3 formal 档。

---

## v0.35 (2026-11-24) 共享审阅对照：锁定现行样本口径与三处报告级缺陷

**责任人**：蔡振辛

### 新增
- `4_Reports/研究流程可靠性复核_20261124.md`：把共享聊天中的流程审查逐条对照到当前代码、数据和论文口径。

### 结论
- 当前数据为 **43 份原始 / 41 份可入 Stage 8 / 22 人规则主分析 / 19 人敏感性 / 2 人剔除**；质量复核建议把 G3_S1 单列可疑，推荐主分析 **21 人**。交接中的“34 份 / 主分析 5 人”是旧状态。
- 共享审查关于 P 不可识别、M-T1 不稳、PPC 过散、Hessian 退化、LOO 只是 plug-in 近似的担忧仍成立，但多数已由论文口径与健康闸吸收。
- 仍有三处会直接误导报告：`--n-ppc` 未控制 PPC、M-T1 PPC 未传 `rho`、`manuscript.py` 把组号当 P 值；另有两处一致性风险：`beta_P` 默认值与交接失效路径。

### 验证
- `check_stage8_run.py` 37/37、`check_stage8_health.py` 27/27、`check_dz_S.py` 全部通过。
- `一致性.py` 发现 1 条：`_交接/当前交接.md` 中的 `python -X utf8 _build_docx_v51.py` 被当作路径检查。

### 下一步
- 先决定主分析采用纯规则 22 人还是剔 G3_S1 后 21 人；再修三处报告级缺陷并补回归测试，随后只跑 M-T3 formal 档。

---

## v0.34 (2026-11-17) 被试筛选改为按 W 分组判定 + 22 人 quick 重跑

**责任人**：蔡振辛

### 新增功能
- `1_Code/Experiment/stage8_stage_in.py`：阈值表（`TIERS`：<10% 主分析 / 10–35% 敏感性 / >35% 剔除）与参照规则（`REF_RULES`：`uniform` 旧规则、`w1800` 新主规则、`min` 稳健性）集中一处；`--rule uniform` 可原样复现旧口径，`--link-dir` 生成 stage8 扁平输入。无被试 ID 硬编码。
- 按 W 规则：43 人 → 主分析 **22** / 敏感性 **19** / 剔除 **2**（1-5、4-3）；旧统一阈值 → **6 / 26 / 11**（已复现）。
- `1_Code/Experiment/stage8_w22_status.py`：固定路径的进度查看器（`--once` / `loop`），读磁盘 ckpt 与日志，输出与 17 人轮同构的 `status.json`。
- `4_Reports/`：`筛查_New_Design_按W_20261117.md/.csv`、`筛查_New_Design_统一阈值_20261117.md/.csv`、`方法_被试筛选_按W_20261117.md`、`stage8_w22_运行记录.md`、`stage8_w22_结果_20261117.md`。

### 结果
- 22 人 quick（`n_em=3/n_draws=12/n_x=21`）8/8 完成，总耗时 24,716.9 s（6 h 52 min）。
- M-T3（四组 Hessian 全正定）：**Δz_S 四组全正**（+0.034/+0.060/+0.032/+0.050，SE/|θ| 0.19–0.70）；**β_S 无跨组一致方向**（G1 +0.238、G2 +0.038、G3 −0.016、G4 −0.049）。
- 与 17 人 d123 的 β_S 符号格局（+ + − −）一致，幅度向 0 收缩；quick 档只作方向判断。
- M-T1 在 G1/G2/G4 出现非正定 Hessian，SE 不可解读，仅作旁证。

### 问题修复
- 修正运行观察器 `stage8_watch.py`：支持无已完成模型时的先验单模型耗时（`--prior-mean-seconds`），并在看板显示启动时间/已用时；此前 22 人 8 模型的 ETA 会被默认 1000 s 严重低估。

---

## v0.33 (2026-11-16) 导师审阅用 Jupyter notebook 四件套（三模型 + 总览）

**责任人**：蔡振辛

### 新增功能
- `1_Code/Notebooks_For_Advisor/` 下四个自包含 notebook，均已在 Lenovo 本机 Python 3.13 全量执行通过、输出随文件保存：
  - `00_总览_三模型对照.ipynb`（13 格 / 5 代码格 / 2 图）：共同骨架 Ω→(d,a,z,t0)、三种 `d(t)` 形状、能力矩阵（谁能拟合、谁能和谁比）。
  - `M-T1_两阶段阶跃_掩蔽后打rho折.ipynb`（27 格 / 12 代码格 / 3 图）：ρ 剖面似然、ρ 单参数 MLE、M-T1 vs M-T3 嵌套检验（LR / BIC）、种子敏感性。
  - `M-T2_斜坡爬升_仅生成器不能拟合.ipynb`（19 格 / 8 代码格 / 2 图）：`g(T)=1−e^{−T/τ_T}` 表、τ_T 三档行为签名、`τ_T→0 ≡ M-T1` 的数值等价；**全篇标注"只有生成器、没有似然，不能拟合"**。
  - `M-T3_单阶段_rho等于1的嵌套特例.ipynb`（18 格 / 8 代码格 / 2 图）：三层数值核对（`p_upper` 差 0.000e+00、密度相对差 6.9e-08、逐试次 logL 差 1.06e-06），以及在 M-T3 数据上放开 ρ 的检验。
- 每个 notebook 第 1 格自动向上定位仓库根（判据 `1_Code/DDM_Core/wfpt.py`），并写明依赖与 `REPO_ROOT_OVERRIDE` 用法；不修改 `1_Code/DDM_Core/`、`1_Code/Experiment/` 任何文件。

### 功能完善
- 口径修正（三处，均在 notebook 内显式说明）：
  1. `β_T = 0` 的对照必须把 `GEN_SD["beta_T"]` 一并置 0，否则个体 ±0.15 抖动会使"对照"带随机 T 斜率、并与 M-T2 的 T 效应重复计数；
  2. 行为面板的正确率改为**以全部试次为分母（遗漏计为错）**——只看已反应试次时，deadline 筛选会抵消甚至反转 β_T 的方向；
  3. 误差棒一律改为**被试间 SEM**（先算每人自己的统计量，再对 N 人求 `SD/√n`），不再把试次合并算二项 SE。
- 图件：M-T3 图 1 图例外移；总览图 M-T1 实线在下、M-T3 虚线在上以免共线被遮；标注加白底不再压线。

### 说明
- 未覆盖 `_交接/当前交接.md`（属 B 角另一会话的进度位）。
- 临时构建/执行脚本只存在于系统 temp，不落仓库。

---

## v0.32 (2026-11-07) 方法学主线总纲 v1 + 三模型索引 + 全景草图 v1

**责任人**：蔡振辛

### 新增功能
- `5_Reference/00_索引与思路历程/研究方法学主线_总纲_v1.md`：方法学主线的单一权威文档，§0–§10。§0 给出 15 字/40 字答辩主张；§1 主链；§2 四道关口；§3 判据改为「可估→可读→可比」；§3.5 改写优先级；§4 三带；§5 三模型索引；§6 M-T2 论证支线；§7 55 人预期改变/不改变；§8 答辩风险 Top5；§9 符号与术语统一表；§10 文件索引与两个已知缺口。
- `5_Reference/00_索引与思路历程/三模型索引_v1.md`：一页速查表，定义/代码/产物/能报/不能报五列，含 M-T2 特殊情况行与二轮读数。
- `5_Reference/00_索引与思路历程/全景_研究路线草图_v1.html`：基于 v0 不覆盖新建；单文件、零外部依赖、灰阶低保真、只三态用色、字号 4 档、无动效。

### 功能完善
- 关口①由「只讲 W 截断」改为「P/T/W 三条轴、三种约束、三种失效方式」；明确 P 是 4 个固定水平，不是连续轴；写明「温佳慧当自变量去预测，本工作当约束去检验」。
- 关口③由「并列多个模型」改为「收敛谱系」：GP（0/40，已排除）→ 形状族（不可裁定）→ lin（采用）→ M-T1/M-T3（嵌套检验；四组 `n_flipped` 全=1，ΔELPD 与 `p_loo` 不可引用）→ M-T2（无似然，论证支线）；§2 与 §5 互相引用。
- 真实数据模型比较定为「不补图」：正文只报 M-T3 的 ELPD；M-T1 的 ΔELPD 标「本轮不可引用，待 formal 档与人数补齐」；§10 缺口条目按此口径改写。
- 新增 §3.5 改写优先级：① 定 §0 主张 → ② 统一符号与数字 → ③ 设计层三轴改写 → ④ 模型层谱系改写 → ⑤ 图；明确第②步优先。

### 说明
- 数字取自四份既有底稿、Stage8 二轮报告与 `假设_模型_参数_对照_v1.md` §2.2，未新增、未四舍五入。
- 未覆盖 `全景_研究路线草图_v0.html` / `.md`；未覆盖 `_交接/当前交接.md`。
- 草图 v1 仍标「待确认」：G2 +17.05 来源、72.3/85.8 与 96/87/71 口径收口、§3.4「8 个参数均可估」与 CRLB 冲突。

### 遗留
- 55 人仍在采集（17/55，4/5/4/4）；组层可估需每组 ≥ `MIN_N_HIER=10`。
- formal 档重跑（`n_em/n_draws/n_x/n_ppc` = 12/50/81/10）未做；M-T1 `n_flipped` 能否转正待验证。
- 正文「超时率」16 处待逐处改为「未正确率（1−ACC）」；docx 待本地重建。
- `stage8_d123/` 只有 g3/g4 模型级 JSON；g1/g2 只有 group 级。

---

## v0.31 (2026-11-07) 全景研究路线草图 v0（HTML 页面 + 纯文本大纲）

**责任人**：蔡振辛

### 新增功能
- `5_Reference/00_索引与思路历程/全景_研究路线草图_v0.html`：单文件、零外部依赖、灰阶低保真全景页。纵向五块：主链（Ω→θ→行为）、四道关口（设计/似然/模型/基准）、三个判据（可估→可用→可比）、三带路线（A 站得住 / B 死路 / C 未走）、三条待拍板论文路线。节点卡固定「代码位置 / 证据文件 / 结论」三字段。
- 同目录 `全景_研究路线草图_v0.md`：同结构纯文本大纲，供不看浏览器时使用。

### 说明
- 页面数字全部取自现有底稿，未新增；4 处未核对到具体文件的地方标「待确认」（A5 证据子目录、B6 否证记录、C2 的 β_ST 符号、C3 是否复用 sv 开关）。
- Edge headless 实测（1280 宽）：文档高约 3,887 px，约 4.3 屏（900 px 视口）。

### 遗留
- 三条论文路线待作者拍板；草图只做结构，未做美化。

---

## v0.30 (2026-11-03) 论文 v5.1（固定标题 + 预测链叙事）+ 研究四 HTML 演示（D139）

**责任人**：蔡振辛

### 新增功能
- 交付件 `毕业论文_蔡振辛_初稿v5.1_图版_20261103.docx`（5.1 MB / 77 页 / 26 图 / 27 表 / 58 篇文献 / 目录已生成）。标题固定为「自我优势效应的实验设计空间优化：基于Ω的 DDM 参数预测与验证」。
- 叙事主线由「口径」改写为「预测链」：Ω（设计）→ θ（DDM 参数）→ 行为；四层口径重述为这条链的四道关口（§1.1–1.4、§3.1、图3-1 注），五项研究对应「可估—可用—可比」。
- 新增 `5_Reference/05_交付件/研究四_两阶段模型与判据_20261103.html`：14 页单文件演示（无外部依赖，←/→、滚轮、点击翻页，页码＋进度条，逐元素入场）。

### 修掉的洞
- **公式与代码不一致**三处：① ρ 的取值域由 [0,1] 改为**代码里的 [0,3]**（上界放宽是为了让「掩蔽后加速」也落在参数空间）；② 起点式由 `a·clip(z_ratio+I·dz_S)` 改为 `z=(z_ratio+I·dz_S)·a`（无截断，dz_S ∈ ±0.45 已保证 z/a ∈ [0.05, 0.95]）；③ 群体分布由「多元正态」改为**对角正态**（代码不估参数间相关），并补上弱信息先验与 EM/Laplace 的 E-M 分工。
- §3.4 重写为式 (3-1)–(3-6)：两阶段漂移、映射（含 f_P 与 β_P 项）、边界、起点、精确 deadline 似然；并写明「P 被试间 ⇒ β_P/β_SP/τ_P 不进逐组似然」。
- §3.5 与 §7.2.4 的 PPC 口径改为实际实现：**12 项全局统计量 + 4 个「身份×匹配」单元各 5 项**、双侧 p_ppc、接受带 0.025–0.975；§7.3.3 表 7-3 加注说明「从被试后验抽样、按各自 576 试次重仿真」。
- §7.3.2 补入「ρ 不是没信息」的 oracle 对照（ρ=0.6 时单人 LRT = 28.1，自由拟合仅 5.95），把结论锁定为「参数化正交性问题，不是加人问题」。

### 验证
- 图表/文献自检（`_v5_check.py` 传入 v5.1 路径）：26/26、27/27、58/58。
- Word 自动验收：Repaginate 通过、77 页、TOC 1–3 级更新、PDF 导出成功；抽页检查公式换行（式 3-2、3-6 已并成单行，避免续行错位）。
- HTML 演示用 Playwright 浏览器实测：封面→第 3 页→左回到第 2 页，标题与页码同步、无残留、控制台无 Uncaught；并用 Edge headless 逐页截图核查 14 页版式（修掉封面坐标裁切、第 4 页标签压线、第 11/12 页柱图标签重叠）。

### 遗留
- 演示文稿的 14 页为「研究四专题」，未覆盖研究一至三与五；若要整篇答辩版需另做一套。
- 论文致谢仍为占位；附录 B 脚本清单待最终核对。

---

## v0.29 (2026-11-01) 论文 v5：10 章重排 + 图表/参考文献规范化（D138）

**责任人**：蔡振辛

### 新增功能
- 交付件 `毕业论文_蔡振辛_初稿v5_图版_20261101.docx`（11.2 MB / 74 页 / 26 图 / 27 表 / 58 条参考文献 / 目录域已更新）。
- 章节由 11 章合并为 **10 章**：两篇文献综述合并为第 2 章；五项研究顺次为第 4–8 章；总讨论/结论为第 9–10 章。图号表号随章重编（图3-1…图8-5、表1-1…表9-2），全部图表均有编号、图题/表题、注释与正文引用（自检 26/26、27/27）。
- 新增两张示意图：`3_Figures/Thesis_v5_20261101/F3-1_framework.png`（四层口径与五项研究的对应）、`F3-3_twophase.png`（两阶段掩蔽模型的轨迹与似然分区）。
- 参考文献重排为 58 条并逐条在正文标注（自检 58/58 无遗漏），格式沿用学校范本的作者—年份制 + 悬挂缩进。

### 修掉的洞
- v4 三处事实错误：① 把 P 写成「自我被掩蔽的试次比例」，实为**练习试次数（0/8/32/120 次，被试间）**；② 新设计 T 写成 3 档，实为 **4 档（33.3/83.3/150/250 ms，2/5/9/15 帧）**且 W 为 3 个 block；③ 未区分两代程序的 W 口径（旧 `deadline=onset+T+W`、新 `deadline=onset+W`），已按 D48 在两代之间显式换算并写入 §3.2 与表 3-1 注。
- 88/87 人两套口径写明分工：冻结行为分析 88 人（G2 后续剔除 1 人 → 87），仅第 8 章展示性重算按 87，主分析 G3–G8 不受影响。
- 第 6 章图（配置 A 产物）与表（配置 C 重跑）口径不一致处，在 §6.3 开头与相应图题显式标注「以表与正文为准」，并把 PPC 结论表述为对配置稳健。
- 生成器 bug：`tblGrid` 列宽原按 `5000/ncol*20` 计算，6 列以上可达 10 万 twips，Word 能打开但**无法重排/导出**；改为按版心 8306 twips 均分后，`Repaginate`/PDF 导出均通过。
- 页眉页脚：模板 header18 残留「致谢」被带到每一页；改为统一页眉「南京师范大学硕士学位论文」+ 居中页码域。

### 验证
- `_v5_check.py`：图题 26/26、表题 27/27 均有正文引用；参考文献 58/58 均在正文出现；10 章标题齐全。
- Word 自动验收：Repaginate 通过、74 页、目录域（TOC 1-3 级）更新成功、PDF 导出成功；抽页人工检查封面/摘要/表格/插图/参考文献版式。

### 遗留
- 第二批数据 17/55 人（31%），组层比较仍只作趋势；ρ 的可识别性需参数正交化，不是加人。
- 致谢正文待补；附录 B 的脚本清单需在提交前按最终目录再核对一次路径。

---

## v0.28 (2026-10-30) Stage S 服务端：场景清单改读总台 + 切场景

**责任人**：蔡振辛

### 新增功能
- 面板插件新增 hub 模块：`loadScenes` / `toScenes` / `pickScene` / `describeScenes` / `readActiveId` / `writeActiveId`（纯函数与磁盘 IO 分开，便于无盘自测）。
- 新增接口 `GET|POST /api/dsh-project-panels/hub`：GET 列场景（缺 id 或 root 的坏条目直接剔除，绝不猜）、POST `{id}` 切场景；清单读不到时交回 `problem` 字段 + 空清单 + `active: null`，不静默装成「没有项目」。
- 项目根从固定常量改成运行期状态：默认取配置 `projectRoot`，之后按「面板偏好 → 配置根 → 清单第一项」三级挑选；切场景先校验登记表有、目录真的在，再落 `current-project.json`。
- 顶栏加场景下拉（清单唯一出处 = 总台 `projects.json`），切场景后网格换 key 重挂全部面板 —— 避免旧项目的数字留在屏幕上（半套数字比报错更难发现）。
- 待办板改按当前项目根取（`createBoard({ getRoot })`），切场景后自动落到新项目的行。
- 顶栏加「总进度 N/M」：从总台 `index/进度.md` 的阶段表数完成数、抽「下一步」前 3 条；读不到索引时该 chip 直接不显示（不拿旧数字充数）。

### 验证
- 插件七份自测全绿：server（14 条路由 + 切场景六种反例）、client（Stage S 源码级契约）、board 13、health 46、render、scenes 14、handover。
- 插件体检 18 条：14 通过 / 4 警告 / **0 失败**（警告都是体量接近红线：客户端 2249/2600 行、服务端 856/900 行、体检 652/700 行、README 16205/16384 字节）。
- 交接 §〇 第 14 次写；`_交接/_tools/一致性.py` 全过。

---

## v0.27 (2026-10-30) 协作三件落地（M4.1/M4.3）+ 脚手架真跑 + 纪律补两节

**责任人**：蔡振辛

### 新增功能
- 总台新增 `tools/派单.py` + `boards/派单台账.jsonl`：只追加事件、状态推导（未投递 → 已投递·等回执 → 已回执·待收尾 → 已销账），四件套（现象/照做/验收/回句）缺一拒收，`ACK_TIMEOUT_H=24` 超时标 ⚠，自证 6/6。
- 总台 `tools/体检.py` 增第 ⑤ 类 `dispatch:check`（⚠ 不阻断：投递只能靠人在 GUI 点开对方会话）；反例测试 11/11 → **12/12**，体检 0/0/12。
- `tools/新项目.py` 真仓库首跑：`academic` 接入（3 项目登记、场景三件、项目侧交接 463B、archive 快照），体检 0/0/18。
- `_交接/工作台纪律.md`：§三 增「派单必须登记台账（add→deliver→ack→close，只有 add = 没投递）」；§四 改名「禁止无限对话与会话超线」，增「≥80% 报一行、≥100% 先写 §〇 再换会话」。

### 修掉的洞
- `新项目.py` 原来往 `projects.json` 写 `log: Log.md` 却不建该文件 ⇒ 新项目第一天就带 ⚠ `log:<id>`；现在 apply 流程补第 ④ 步建 Log.md，`--dry-run` 计划同步显示。
- 待办板去脏 17→6：删 8 条重复/过期跟踪行（`[x]` 留证不删），M4.1/M4.3/脚手架试用销账，M4.2 定案纪律化（判据 `acp_status` 只在会话内，做工具就是假判据），M2.1 仍挂起。

### 验证
- `tools/体检.py` 0 阻断 / 0 警告 / 12 通过；`tools/测试体检.py` 13/13；`tools/交接.py check` 四问齐全。

---

## v0.26 (2026-10-30) 工作台差距审计 + 纪律落地 + 一致性自检器（P0-3 / P0-4）

**责任人**：蔡振辛

### 新增功能
- 审计报告 `6_Workbench/审计-与淋雨家工作台差距-20261030.md`：对照淋雨家工作台五问（跨窗口协作 0/5 未实现、自动归档≈60%、宪法≈70%、UI≈75%），并给 P0/P1/P2 照搬清单。
- 新增 `_交接/工作台纪律.md`（项目宪法 v1）：只认机主 / 单一权威 / 派单与回执（投递通道未接，先人工中转）/ 禁止无限对话 / 修改权分层 / 记忆三层。
- 新增 `_交接/_tools/一致性.py`：C1 交接缺小节 / C2 索引死条目 / C3 §〇 超 4096 字节 / C4 覆盖写前没留快照，`--selftest` 需 4/4。

### 修掉的洞
- C2 先按文档目录解析、再退回工作区根、最后按文件名全工作区兜底（索引习惯「目录在上一行、只给文件名」），`{}` 占位与 glob 跳过。
- 实跑抓到 1 条真死条目并修好：`5_Reference/README.md` L242 指向 `正式采集_候选设计_v1.md`（从未存在，实际是 `正式采集_候选设计.md`）。

### 遗留
- P0-1 / P0-2 当天完成（机主放开文件权限后直接执行，未用备用脚本）：审计报告复制进总台 `docs/`（SHA256 一致，15704 B）；总台 `index/总索引.md` 删掉「插件·留档·搁置」行、补插件/纪律/审计三行（41→43 行）；总台 `tools/体检.py` 恢复可写，11 绿并重生成 `index/体检报告.md`。
- 备用补丁 `_交接/_tools/总台同步.ps1` 保留（幂等 + 回读校验），权限再收紧时可用；未执行。

---

## v0.25 (2026-10-30) 工作台插件 P5：待办收成一处 + 归档快照 + 键统一 + 拆出 boardStore

- 待办板唯一落点改为总工作台 boards/待办板.md，每行带项目标签；插件只改自己标签的行，别人的项目行与人写的说明一个字不许动。
- 修掉认领 bug：板上已有任何项目标签时，无标签行谁都不许认领（此前先打开面板的项目会把别人的活改写成自己的标签）。
- 体检的阻断项改为写进总板并带去重键，问题修好后下次体检自动打勾（人工与机器同一句标记，不再各写一份）。
- index.js 撞体积红线（33098/32768 B），把待办落盘层拆到 dsh/boardStore.js：781 行 / 29080 B，该判据由 fail 转 warn。
- 自测 7 份全绿：test-health 46 条、test-board 13 条、test-server 14 条接口，其余四份照旧；真项目探针：待办读总板、正文无标签、归档可读。
- 遗留：交接面板与待办面板需重启 DSH Desktop 验收；总览的「总进度」摘要尚未做。

## v0.24 (2026-10-29)

**责任人**：蔡振辛

### 新增功能
- **按 `5_Reference/08_工作流` 重做的 v2 运行时架构图 + 工作流公式示意图**（取代 v1 的"生成模型规格"版本）
  - 仓库位置：`1_Code/Animation_Manim/Architecture_Visualization/`（v1 已归档到 `Architecture_Visualization_v1/`）
    - `SPE_workflow_architecture_v2.html`（archify 单文件 784 KB，sha256 `57f1c390…`）与 `candidate_v2.json`；全部回执/截图在 `.archify/architecture-spe-workflow-20261029-133937/`
  - PPT 副本：`Desktop/.../_通用_项目介绍/PPT/SPE_workflow_architecture_v2.html`；公式示意图 `figures/speddm_wf_f01..f07.png` + 脚本 `make_workflow_figures.py`
  - **12 个组件**：Participants → Experiment Program (v4.9, 576 试次) → Real Data Batches → Admission & QC Gates（intake/qc G1–G9/S6）→ One-Command Pipeline → Hierarchical DDM Fit（Laplace-EM · M-T1/M-T3）→ LOO Health Gate → Thesis Drafts & Figures；外加 Simulation Line（Stage 2–5）→ CRLB Design Evaluator（D4）、Stage-9 GP Optimizer、Reference Data（87 历史 + SPE-DB）
  - **一条加粗主路径**（采集 → 入库质控 → 一键流水线 → 层级拟合 → LOO 闸门 → 可引用结果），以及 **4 个信任区**：实验机（外部输入）· 已入库真实数据（v4.1 txt 契约）· 模拟线（假设真值、不碰真实数据）· 可引用结果（LOO 闸门后）
  - **5 张卡片**：主路径 / 闸门与判据 / 公式（F1–F7）/ 外部依赖与环境 / 范围与已知限制
  - **公式示意图 7 张**：两阶段漂移（M-T1 vs M-T3）、Laplace–EM、PSIS-LOO 与三道闸、PPC 12 项 95% 带、CRLB 与所需人数、Stage-9 目标 J + GP/EI、D4 设计网格（4T×3W×576）
  - 证据引用全部为**已提交**文件（08_工作流 5 份 + 程序/DDM_Core/AutoRA/文档共 17 个路径），绑定 revision `ff6e0cc0`

### 与 v1 的实质差异
- 从"SPE–DDM 生成模型规格（2026-10-11）"改为**当前工作流事实**（Stage 0–9、一键流水线 D98、LOO 健康闸门 D73–D76、Stage 9 冻结目标、D4 定稿）
- 移除 v1 的 HDDM 容器/真值隔离结构，改为 intake/QC 闸门、v4.1 输入契约、模拟线隔离、可引用结果闸门
- deadline 口径按 **D48 两代**写法（v4.1 `onset + W` vs 历史 `onset + T + W`，换算走 `spe_timing_convention.py`）

### 验证
- archify finalize 四道门全 pass（validate/deliver/check/browser-check），0 诊断，无绕行/交叉提示
- visual-check 5 项全 pass；4 张截图（1440×900、2048×1320 × 深浅）已人工目视复核
- 7 张示意图逐张检查，修正了 F5 人数标注重叠与 F6 三次版面挤压（标题/面板/公式越界）

### 工具链
- archify 报告有新版本（3.0.1 → 3.2.0），**未自动升级**（需用户决定）
- 修复几何后按 SKILL 用 `--out-dir review-2` 重跑，避免旧 browser 证据归属冲突（10-13 的坑 3 再次生效）

---

## v0.23 (2026-10-28)

**责任人**：蔡振辛

### 新增功能：交接归档快照（工作台阶段 A / V7）
- 覆盖写 `_交接/当前交接.md` 之前，自动把上一版存进总工作台 `DSH_Workbench\archive\gp-experiment\`（保留最近 10 份，按时间戳+序号排序裁剪，非快照文件不碰）。
- 新增 `POST /snapshot` 手动存快照；交接面板加「存快照」按钮，副标题显示「归档 N 份」。
- 场景 id 从总工作台 `projects.json` 按项目根反查，查不到退回目录名 —— 同一套插件单项目也能用。
- 体检新增第 17 条判据 `handover:archive`（目录可读 / 最新一份含 §〇 / 份数 ≤ 12），并造了 5 个反例。
- 「内容没变不归档」「同分钟加序号」两条规则是为了不让快照刷成一堆重复品。

### 问题与信号
- 体检从 16 全过变成 **14 通过 / 3 警告**：`dsh/index.js` 869/900 行（96%）、`dsh/health.js` 630/700 行（90%）、`README.md` 161/260 行。**没有改判据迁就现状**，而是把「拆 index.js」记进待办。

### 验证
- 六份自测全过：`test-handover` / `test-health`（46 条）/ `test-server`（13 条接口）/ `test-client` / `test-scenes` / `test-render`。
- 命名统一后复跑：六份仍全绿；真项目探针第二次通过（归档 3 份、`handover:archive = pass`）。
- 真项目探针 `probe_archive.mjs`：快照落盘、内容逐字一致、原文件未动、`handover:archive = pass`。

### 文件变更
- 工作台仓库：`dsh/index.js`、`dsh/health.js`、`lib/client.js`、`_evidence/test-handover.mjs`、`_evidence/test-health.mjs`、`_evidence/test-server.mjs`、`README.md`、`_evidence/v7-2026-10-28.md`（新）
- 总工作台：`archive\gp-experiment\交接-20261028-222200.md`（首份快照，命名已与 `tools\交接.py` 统一）
- 本项目：`_交接\当前交接.md`、`_交接\_tools\patch_a.py`、`_交接\_tools\patch_a2_unify.py`、`_交接\_tools\probe_archive.mjs`、`_交接\_tools\write_a_records.py`、`Log.md`

### 补充：快照命名统一（同日晚）
- 发现总工作台 `tools\交接.py`（M3.3）早就在写同一个 `archive\<id>\` 目录，命名是 `交接-YYYYMMDD-HHMMSS.md`；插件侧原来是 `当前交接-YYYYMMDD-HHMM.md`。
- **两个入口、两套 glob、各留 10 份 ⇒「保留最近 10 份」名存实亡**。已把插件侧统一到 `交接-YYYYMMDD-HHMMSS.md`（含秒、同秒加 `-2` 后缀），并把已存在的 `当前交接-20261028-2222.md` 迁移为 `交接-20261028-222200.md`。
- 改完 `test-health` 先红了 3 条（夹具还在用旧命名）—— 这正是判据该有的反应；夹具改完 `ALL 46 PASSED`。


---

## v0.22 (2026-10-28)

**责任人**：蔡振辛

### 新增：总工作台（DSH_Workbench）骨架
- 目标形态定为「**场景 = 项目**」：场景是身份与长期记忆的家，项目是进度与资料的家，两者不重复存同一事实。
- 新建 `D:\GitHub_programe\GitHub\DSH_Workbench`（git 已初始化，首次提交 `71ec5a2`，作者蔡振辛，远端待挂 private）：
  - `projects.json` —— 场景登记表，第一个场景 `gp-experiment` 指向本项目根；
  - `boards\待办板.md`（最终全机唯一落点，行首带【项目 id】）、`boards\通知看板.md`；
  - `index\总索引.md` —— 四状态台账（活 / 常备180天 / 留档 / 待清7天）；
  - `scenes\gp-experiment\` —— 定位卡 / 画像 / 私有记忆（对应参考实现图里「场景1」框内的几件）；
  - `archive\gp-experiment\` —— 交接快照目录（`.gitignore` 排除，不进 git）；
  - `AGENTS.md` 注入层（1.3 KB，只写"去哪找"，不写正文）。
- 决策记录：① 待办板唯一落点 = 总板（插件阶段 C 切换，切换前仍以项目内 `_交接\待办板.md` 为临时唯一落点）② git 现在就 init ③ 插件暂不改代码，多项目切换留到阶段 C。

### 验证
- `git log` 首条提交在位；`.gitignore` 实测生效（`git check-ignore` 命中 `archive/**/*`）；骨架 11 个文件全部落盘。

### 文件变更
- 新增（工作台仓库之外的独立目录）：`DSH_Workbench` 全部 11 个文件 + `.git`
- 本项目：`_交接\总工作台规划_20261028.md`（新）、`_交接\当前交接.md`、`_交接\待办板.md`、`Log.md`

---

## v0.21 (2026-10-28)

**责任人**：蔡振辛

### 新增功能：工作台场景配置驱动（V6 / P3）
- 版式从 `lib/client.js` 硬编码搬进插件根目录 **`scenes.json`**：加场景/调分栏只改配置，不动代码。新增 `GET /scenes` 只读接口；配置坏了整份退回内置默认，并把问题原文交回客户端（顶栏提示）。
- 新增 `dsh/scenes.js`：`DEFAULT_SCENES` + `ALL_PANEL_IDS` + 校验器（未知面板 id / 同场景重复面板 / 场景 id 重复 / 空 rows / 坏 JSON 全部 fail）+ `readScenes()` 区分「没有文件」「文件坏了」「文件合法」三种来源。
- 第 4 个场景 **「收工」**（左：当前交接；右：待办 + 便利贴）是**纯配置新增**，没有改一行代码 —— 作为以后加场景的样板。
- 体检从 13 条扩到 **16 条**：新增 `config:scenes`（配置本身合法）与 `config:scenes-readme`（README 场景表 ↔ 生效场景，防止「只改配置忘了改文档」）。
- 客户端 `nodeFor` 对未知面板 id 改为返回空 —— 以前会把未知 id 悄悄渲染成 AI 对话面板。

### 问题修复
- 新增 `scenes` 路由后 README 未同步（仍写「11 条接口」），被 `index:routes` 双向比对当场抓出 → 改为 12 条。
- `dsh/scenes.js` 加了体量红线后，`test-health` 夹具缺该文件，导致 3 条断言连带失败 → 夹具补桩文件。

### 验证
- 六份自测全部通过：`test-client` / `test-scenes`(14) / `test-handover` / `test-render` / `test-server`(12 接口) / `test-health`(41 条检查)。
- 真项目探针：`16 条判据：16 通过 / 0 警告 / 0 失败`。

### 文件变更
- 工作台仓库：新增 `dsh/scenes.js`、`scenes.json`、`_evidence/test-scenes.mjs`、`_evidence/p3-2026-10-28.md`；改 `dsh/index.js`、`dsh/health.js`、`lib/client.js`、`_evidence/test-server.mjs`、`_evidence/test-health.mjs`、`README.md`
- 本项目：`_交接/当前交接.md`、`_交接/待办板.md`、`Log.md`

---

## v0.20 (2026-10-28)

**责任人**：蔡振辛

### 新增功能：工作台体检层（V5）
- 工作台仓库 `dsh-my-project-workbench` 新增 `dsh/health.js`，**13 条判据**：体量 4 + 索引 5（面板表 / `__test.panels` / 接口表 / 自测脚本 / 正文数字）+ 交接 3（§〇 四问齐全 / 距今新鲜度 / 指针指向的文件存在）+ 待办板 1（身份键合法）。
- 新增接口 `health`：`GET` 只读出报告（`status` + 每条判据实测值 + `digest`），`POST {append:true}` 才把 ⛔ 项写进 `_交接/待办板.md`（同一件只留一行，`[x]` 记 `staleDone` 不算已修）。
- 「当前交接」面板下半截显示体检读数（状态 + 通过/警告/失败 + 最多 5 行 digest），一个按钮「跑体检并记待办」。
- 实现规矩四条：`scanned===0` 一律 fail；索引锚点不命中即 fail；量纲用磁盘字节与 `\n` 计数；阈值定在预算位置（越 85% 告警），「会红」由 38 条反例证明而非生产环境常红。

### 问题修复（体检第一天抓出的三个真问题）
- **两段判定缺失**：初版用项目根找 `lib/client.js`，换项目就全红 → 拆成「工作台自身」与「当前项目」两段判定。
- **`__test.panels` 少 2 项**（缺 `handover`/`arch`）：测试少覆盖两个面板 → 补齐为 12↔12。
- **§〇 里混入跨仓库路径**：指向工作台仓库的 `_evidence/v4-2026-10-28.md`，项目根里不存在 → 改为普通文字说明归属。

### 验证
- `test-client` / `test-handover` / `test-render` / `test-server` / `test-health` 五份全部 `PASSED`（`test-health` 38 条检查，13 条判据各造红至少一次）。
- 真项目只读探针：`13 条判据：13 通过 / 0 警告 / 0 失败`，§〇 2499/4096 字节，四问齐全。

### 文件变更
- 工作台仓库：新增 `dsh/health.js`、`_evidence/test-health.mjs`、`_evidence/p2-2026-10-28.md`；改 `dsh/index.js`、`lib/client.js`、`_evidence/test-server.mjs`、`README.md`（V5 章节）
- 本项目：`_交接/当前交接.md`（§〇 覆盖写）、`_交接/待办板.md`、`Log.md`

---

## v0.19 (2026-10-28)

**责任人**：蔡振辛

### 补记：v0.18 → 本版之间漏记的工作（2026-10-14 至 10-28）
> 这 15 天有实质推进但没回写日志，属记忆漏记。以下按已确认的结论补记，具体数字以对应文档为准。

- **D48 决策落定：`deadline` 口径分两代**。现行 v4.1（`1_Code/Experiment/exp_matlab/Exp_Design_Formal.m`）为 `deadline = onset + W`，可反应时长为 `W − T − 200 ms`；历史 v2 程序与 `1_Code/AutoRA_SPE/spe_design_model.py` 为 `onset + T + W`，可反应时长为 `W − 200 ms`。两者差**恰好 `T + 200 ms`**，换算只许走 `1_Code/AutoRA_SPE/spe_timing_convention.py`，不得跨代套用 W。
- **SPE「匹配 / 非匹配 × 自我 / 他人」交互检验已执行**，用于判断四层 SPE 结构是否有实证支撑。
- **建模决策三条**：① 保留四层，但**只覆盖 self↔stranger 一格** ② 旧 87 人数据**只作展示、不当结论依据** ③ Practice-Effect 纳入步骤 1 重算，**统一口径**。
- 同期完成工作台仓库 `dsh-my-project-workbench` 的 **V3**（常用入口面板、`homeFolders` 快捷夹、固定组标签、状态小字写绑定对象），见该仓库 `_evidence/v3-2026-10-28.md`。

### 新增：AI 交接层（本项目 `_交接/`）
- **`_交接/当前交接.md`**：私有层「§〇 当前交接」，**覆盖写不追加**、全文 ≤ 4096 字节，只答四问（我是谁 / 干到哪 / 下一步 / 卡在哪）+ 一行"细节在哪"指针。换会话前必须覆盖写这一份，这是唯一入口。
- **`_交接/待办板.md`**：共享层「该做什么」的**全机唯一落点**，一行一件 `- [ ] YYYY-MM-DD 事项`；工作台 `todos` 面板已改落这份文件（老数据首次读取自动迁移）。
- **`AGENTS.md`（项目根，注入层）**：只放"不读就会白干"的铁律 + 单一权威表（进度 → §〇；流水 → 本文件；事实口径 → `5_Reference/AGENTS.md` §三；索引 → `5_Reference/README.md`；待办 → 待办板；长期决策 → cg）+ 会话卫生。
- **判据来源**：参考仓库 <https://github.com/mashanglinyu/luanyujia-workbench>（MIT）`00-核心机制\二-记忆机制.md`。全量副本已落在工作台仓库 `docs/reference/luanyujia-workbench-main\`（145 个文件）。

### 验证
- 工作台四条自测全部 PASS：`test-handover.mjs`（10 项，**三个反例必须报错**：空文件 / 超 4096 字节 / 缺「卡点」）、`test-server.mjs`（10 条路由）、`test-client.mjs`（12 个面板）、`test-render.mjs`（渲染与弹性）。
- 真项目只读探针：§〇 判据 `ok=true`、缺字段 0、1951/4096 B；待办 3 条从 `_交接/待办板.md` 正确解析。
- 待人工确认（需重启 DSH Desktop）：handover 面板出现在「项目总览」、能读能覆盖写、缺字段与超线会标红。

### 文件变更
- 新增: `_交接/当前交接.md`、`_交接/待办板.md`、`_交接/_tools/patch_p1.py`、`_交接/_tools/probe_handover.mjs`、`AGENTS.md`
- 变更: `Log.md`（本条）
- 仓库外: `D:\GitHub_programe\GitHub\dsh-my-project-workbench`（V4 交接层，见其 `_evidence/v4-2026-10-28.md`）

---

## v0.18 (2026-10-13)

**责任人**：蔡振辛

### 新增功能
- **《SPE–DDM 生成模型与设计空间建模》规格（v0.1）的运行时架构图 + 公式示意图**
  （交付到 CV/申请材料的 PPT 目录，不在本仓库内，见文末）
  - **架构图**：archify v3.0.1 生成 `SPE-DDM_runtime_architecture.html`（单文件 784 KB，可切深浅主题、可导出 PNG/SVG）
  - **12 个组件**：Design Space → Trial Spec & Truth → Drift Magnitude Model → Boundary Policy Model → First-Passage Simulator → Observation Mapper → Simulated Trials → Bayesian DDM Fitter → Recovery & Model Comparison → Design-Space Optimizer（闭环回 Design Space），外加 Simulation Truth 与 Real SMT Data（external）
  - **一条加粗主路径**（生成 → 观测 → 拟合 → 恢复 → 设计优选 → 下一轮，闭环）
  - **4 个信任边界区**：Simulation zone（生成侧，真值分离）· Inference container（HDDM / PyDDM 容器）· Scoring zone（真值不得进入拟合器）· External data zone
  - **5 张说明卡片**：主路径 / 公式清单 F1–F8（指向示意图）/ 外部依赖 / 信任规则 / 范围与未决项
  - **公式示意图 8 张**：`figures/speddm_f01..f08`（Wiener 扩散过程、符号漂移编码 v=q·d、f_P/Q_T 饱和函数、d(P,T) 加性漂移面、W0/W1/W2 边界政策、deadline 与 timeout、G0–G3 嵌套族、恢复与设计优选闭环），脚本 `make_formula_figures.py`（沿用既有 PPT 配色，全英文标注）
  - 证据引用绑定 revision `84572d25`，且全部为**已提交**文件（`sim_utils.py`、`生成模型编码约定审查_20260930.md`、`路线B模型规格与遗漏建模路线_20260930.md`、`AutoRA_SPE/*`、`automation/pipeline.py`、`param_recovery_frozen6.py`、`model_comparison_frozen6.py`、`ppc_frozen6.py`、`step2_hddm_fit.py`、`Dockerfile.hssm` 等）

### 环境与工具链（本次踩坑，已解决）
- **matplotlib 字体缺下标字形**：Arial 无 Unicode 下标（₀ ₚ ₜ ₛ）→ 渲染成方块；公式记法统一改 ASCII（d_0、f_P、β_P、A_min）
- **archify 端点走向校验**：手写 `via` 的最后一段必须与目标的 `fromSide/toSide` 垂直，否则报 `clean-flow/endpoint-side-direction`；把关联节点对齐成同行/同列（共用中心线）可让折弯自动消失
- **同一输出路径重跑被旧证据挡住**：报 `viewer/evidence-path-conflict`（旧 `*.browser-check.json` 属于上一版产物）→ 将旧产物与回执移入 `superseded/` 后重跑通过（替代法：`--out-dir review-2`）
- **规格文档尚未入库**：`SPE_DDM_Generative_Model_Specification.md` 仍是未跟踪文件，其内容不能作为 archify 证据源，故改引已提交的同类文件

### 验证
- archify finalize 四道门全部通过（validate / deliver / check / browser-check），0 诊断，且不再报告绕行/交叉
- visual-check 5 项全 pass，生成 4 张截图（1440×900、2048×1320 × 深浅）并已人工目视复核：主路径连贯、无交叉、无标签重叠
- 8 张公式图逐张目视检查并修正越界/重叠（F4 图例与柱状图、F5 三面板越界、F6 文字区、F1 边界标签）

### 文件变更（仓库外：Desktop/项目/我的项目/Curriculum Vitae/05_申请_实验室/_通用_项目介绍/PPT）
- 新增: `make_formula_figures.py`、`figures/speddm_f01..f08.png`、`SPE-DDM_runtime_architecture.html`
- 新增: `.archify/architecture-speddm-generative-20261013-101157/`（candidate.json、speddm-runtime.html、finalize/browser-check 回执、visual-check 截图、superseded/）

---

## v0.17 (2026-10-01)

**责任人**：蔡振辛

### 执行结果一：M3 收敛诊断完成（升级到 4 链）

`step2_hddm_fit.py` 新增 `--chains N`（多链）+ 自动 **R̂ / ESS** 诊断。8 组全部按配置 C 口径重跑：
**4 链 × 8000 draws / 2000 burn（留存 6000/链）**，`p_outlier=0`，Drop 口径。

| 组 | 核心参数 R̂ 最大 | ESS 最小 | 超标 | NaN |
|---|---|---|---|---|
| g1 | 1.028 | 129 | 0 | 0 |
| g2 | 1.001 | 5430 | 0 | 0 |
| g3 | 1.003 | 3850 | 0 | 0 |
| g4 | 1.001 | 7122 | 0 | 0 |
| g5 | 1.001 | 6513 | 0 | 0 |
| g6 | 1.001 | 6256 | 0 | 0 |
| g7 | 1.000 | 9665 | 0 | 0 |
| g8 | 1.000 | 9633 | 0 | 0 |

**判据（R̂ < 1.05 且无 NaN）：✅ 8/8 通过。** g1 的 ESS 最低（129）符合预期——它只有 1625 个有效试次，
是全库最小的条件组。

**派生量对账（4 链 vs v0.16 的 1 链）**

| 量 | v0.17（4 链） | v0.16（1 链） | 结论 |
|---|---|---|---|
| Δv | **+0.403 ± 0.209** | +0.407 ± 0.195 | 几乎相同 |
| Δb | **+0.042 ± 0.029** | +0.042 ± 0.029 | 相同 |
| b 自我 / b 陌生人 | +0.075 / +0.033 | +0.075 / +0.033 | 相同 |

→ **v0.16 的单链结论本就已收敛**，多链只是把"未做收敛诊断"这个未决项补上，数字无需修订。

**两处防"静默失败"的措施**（缝 `kabuki` 的坑）：`kabuki.sample(chains>1)` 会把单链异常
`except Exception: return None` **吞掉**，于是链数悄悄变少而脚本毫不知情。step2 因此显式比对
`model.chains` 与请求链数，不一致直接报错；R̂ 为 NaN 的个数单独计数，不与"超标"混为一谈。

**运行方式**：容器被限制为 **8 核**（`NanoCpus=8`），故按 4 批并行、每批 2 组 × 4 链（各写
`model_spec_part*.json` 分片，避免并发覆盖），跑完合并回 `model_spec.json`。实测 16 条链争抢 8 核时
速率稳定在 ~0.4 s/iter，无退化。全程约 2 小时。

### 执行结果二：阶段 1「遗漏进似然」的代码落地

**① 解析 `P(遗漏)`** —— 新增 `1_Code/Python_HDDM_Nonmatching/omission_likelihood.py`

恒定边界 Wiener 首达时的生存函数，闭式谱级数：
`S(D) = (2π/a²)·e^{−v²D/2}·e^{−v·z·a}·Σ_k k·sin(kπz)[1−(−1)^k e^{va}]/(v²+(kπ/a)²)·e^{−k²π²D/(2a²)}`，
`P(遗漏) = S(deadline − t0)`。D≤0 时返回 1。

**② 逐格遗漏势函数** —— 新增 `1_Code/Python_HDDM_Nonmatching/omission_potential.py`

在 HDDM 的 pymc2 模型上挂一个 `pm.Potential`：
`logL_遗漏 = Σ_格子 n_遗漏(格子)·log P(遗漏 | θ_格子, deadline)`。
父节点直接复用观测节点 `wfpt(cell.identity).subj` 的 `parents`——
它们**恰好**是该格的 `(v, a, z, t)`（`z` 已是 Φ 还原后的 `z_subj(cell).s`），
因此"逐格"与"口径一致"两条硬约束由构造保证，不必自己拼层级先验。

**③ 三臂对比运行脚本** —— 新增 `1_Code/Python_HDDM_Nonmatching/step4_omission_aware_fit.py`
（`drop` / `censor` / `omission`，共用 M3 规格与采样设置）。多链在脚本内**自己循环**——
kabuki 的 `chains>1` 会 `deepcopy` 后用 `nodes_db` 重建 MCMC，**把势函数丢掉**。

### 一条方法论发现：仿真器的 √dt 离散偏差（影响全项目）

拿解析式与唯一事实来源 `sim_utils.simulate_trials` 对账 12 个真实条件：

| 口径 | 解析 vs 仿真 MAE |
|---|---|
| 项目 dt = 0.002 | 0.0204 |
| 细步长 dt = 0.0005 | 0.0107 |

比值 **0.5 = √(1/4)**：误差精确按 **√dt** 收缩，故残差是**仿真器的离散偏差**（EM 只在网格点判越界，
漏掉"越界后折回"的路径），不是解析实现的错。**据此把自检判据定为"误差必须随 dt 收缩"**，
而不是固定阈值——固定阈值既可能放过实现错误，也可能冤枉正确的实现。

> ⚠️ 这条附带解释了 v0.16 的一项残留：PPC 里"仿真一致高估正确率 +0.03~+0.10"，
> 其中约 0.02~0.05 可能就来自 `sim_utils` 在 dt=0.002 下的遗漏率离散偏差。**待阶段 2 的 PPC 复核确认。**

自检中还抓到过一个真 bug：最初的谱级数**漏了起点规范变换因子 `e^{−v·z·a}`**，误差达 0.23；
是靠 dt 扫描才暴露出来的（单看"MAE 0.23"无法判断是公式错还是仿真错）。

### 三臂冒烟（g1，400 draws / 150 burn，单链——**数字不可解释，只证管道通**）

| 臂 | 试次 | 用时 | v(0) | v(1) | a |
|---|---|---|---|---|---|
| drop | 1625 | 175 s | −0.127 | −0.019 | 0.362 |
| censor | 5720 | 201 s | **−5.034** | −4.871 | 0.889 |
| omission | 1625 | 555 s | −0.104 | −0.062 | 1.148 |

**Censor 臂的 `v ≈ −5.0` 是 §4.2 所证偏差的现场演示**：g1 有 71.6% 的试次是遗漏，
把它们全部伪造成"恰好在截止时刻按错键"，等于往数据里注入数倍于真实信号的反向证据，
漂移被压到 −5。**该臂只能作对照，不可作为结论**。

**势函数确实在起作用**：omission 臂全程 logp 从 **−7970.69 → −1458.52**（改善 6512 个对数单位）。

### 关键前置确认（spike）
- **容器的 HDDM 是 pymc 2.3.8，不是 PyMC v5**。规格文档 §5 步骤 2 的伪代码
  （`pt.constant` / `with pm.Model():`）照抄无效，须按 pymc2 改写。
- 可行路径：把 `pm.Potential` 与节点**一起**交给 `pm.MCMC`，再 `model.pre_sample()`——
  必须在 `pre_sample` 分配 `SliceStep` **之前**让势函数进入节点集合，事后追加拿不到正确计算集。
- `SliceStep` 无梯度，兼容不可导的解析式（契约 C6 在 pymc2 下更容易满足）。

### 性能：谱级数矩阵化
势函数在一次迭代里会被调用上百次（每个随机节点的步进器都要算一遍），逐项 Python 循环会把采样
拖慢 3 倍以上。改成矩阵形式（`(K, n)` 一次算完所有 k 项）后：**2.12 ms → 0.53 ms / 次（快 4×）**，
且与循环版逐点最大差 **1.3e-13**。项数上界由指数因子解析给出：`K ≈ √(2·log(1/tol))·a/(π√D)`。

### 三级自检（全部通过）
1. **`omission_likelihood.py`**：矩阵版 vs 循环版 ≤ 1e-10（实测 1.3e-13）；解析 vs 仿真误差随 dt 收缩（比值 0.502）
2. **`omission_potential.py`**：逐格结构与父节点对账 44 格，结构错误 **0** 条；pymc 路径的 logp 与
   独立重算 **差 0.00e+00**
3. **遗忘数对账**：进入似然的遗漏数 4095 = 遗漏文件 4095，无未覆盖格子

### 未决
- **三臂正式对比未跑**（只跑了 400 draws 冒烟）：需在无争抢的机器上按 2–4 链跑齐 8 组，
  再套 §5 步骤 4 的四项判据（逐条件遗漏率 / responded 正确率 / RT 分位 / 三臂参数差异）
- **`T+200` 点质量项未做**（规格文档 §4.3 阶段 2）：g1 有效窗口仅 100 ms，该项缺席对 g1 影响最大
- **未做 PPC**：需用新口径复核 v0.16 的"仿真高估正确率"是否部分来自 √dt 偏差
- 模型比较（M0/M1/M2）按用户决定暂缓

### 文件变更
- 修改: `1_Code/Python_HDDM_Nonmatching/step2_hddm_fit.py`（`--chains` / `--spec-file` / arviz R̂+ESS / 链数核对）
- 修改: `1_Code/Python_HDDM_Nonmatching/step3_extract_params.py`（读 `stem` 字段）
- 新增: `1_Code/Python_HDDM_Nonmatching/omission_likelihood.py`（解析 P(遗漏) + 双口径自检）
- 新增: `1_Code/Python_HDDM_Nonmatching/omission_potential.py`（逐格势函数 + 接线自检）
- 新增: `1_Code/Python_HDDM_Nonmatching/step4_omission_aware_fit.py`（三臂对比）
- 新增（spike）: `_scratch/spike_hddm_potential.py`
- 更新（拟合产物）: `2_Data/Real_Data/HDDM_Traces_Nonmatching/modelM3_*{stats.csv,traces.npz,traces.pkl,_conv.csv}`、`model_spec.json`
- 新增（三臂产物）: `2_Data/Real_Data/HDDM_Traces_Nonmatching/omission_arms/`（冒烟）

---

## v0.16 (2026-10-01)

**责任人**：蔡振辛

### 执行结果：M3 全量拟合完成（87 人 / 8 个条件组）

在 Docker HDDM 1.0.1RC 中跑完 `step2_hddm_fit.py --model M3`（8 组 × 3000 draws / 500 burn，单链，**Drop 口径**），本机跑 step3 + 后验预测检验。

**派生量（后验均值 ± 跨组 SD）**

| 量 | 均值 | 逐组 | 8/8 同号 |
|---|---|---|---|
| **Δv**（证据优势） | **+0.407 ± 0.195** | +0.12 / +0.50 / +0.46 / +0.73 / +0.54 / +0.19 / +0.38 / +0.33 | ✅ 全为正 |
| **Δb**（匹配键偏向差） | **+0.042 ± 0.029** | +0.01 / +0.01 / +0.01 / +0.07 / +0.08 / +0.04 / +0.06 / +0.06 | ✅ 全为正 |
| b 自我 | +0.075 ± 0.024 | — | — |
| b 陌生人 | +0.033 ± 0.023 | — | — |

**与独立 SDT 旁证对账（v0.10/v0.11 的 87 人数据）**

- **Δv = +0.407 vs Δd′ = +0.410** —— 两个完全独立的方法（层级 DDM vs 描述性 SDT）给出几乎相同的数字
- Δb = +0.042 vs Δc = −0.24（方向一致：自我更偏向匹配键）
- **b 陌生人 = +0.033 > 0** —— 即使陌生人条件下也偏向匹配键，**实测确认 `z0` 不能钉在 0.5**（规格文档 §3.2 第 3 条）

**后验预测检验（`_scratch/ppc_m3.py`，用 `sim_utils` 仿真 4000 试次/格）**

- 四格正确率绝对误差：**均值 0.060、最大 0.126**
- **`P(正确|匹配) + P(正确|不匹配)`**：观测 1.315（陌生人）/ 1.433（自我），仿真 1.375 / 1.510
  → 模型能产生 > 1 的和（**旧单 v 设定在数学上被强制为 1.000**），修复生效 ✅
- **残留系统性偏差**：仿真一致地略微**高估正确率**（多数格 +0.03 ~ +0.10）——
  与 Drop 口径的已知偏差方向一致（丢弃遗漏截断了 RT 右尾 → 拟合出偏大的 v → 过度自信）。
  **这正是 §5 阶段 1（遗漏进似然）的实证动机。**

### 执行阶段修掉的两个 bug
- **`step2` 调用点参数错位**：改了 `fit_one` 签名却漏改调用点（`fit_one(df, gid, ...)` vs `(gid, df, ...)`），启动即崩。已修。
- **🔴 HDDM 会就地改写传入的 `depends_on` dict**（`'identity'` → `['identity']`）。
  step2 传的是模块级常量本身，常量被污染后 `derive` 里 `z_key == 'cell'` 永远为假，
  **Δb 被静默丢弃且不报任何错**。这是最危险的一类 bug——若未发现，论文里只会剩下 Δv 一个成分。
  修法：step2 传 `copy.deepcopy`（`model_spec.json` 现正确记录为字符串）、step3 加 `single()` 归一化，
  并补 `M3_list` 回归用例进离线自检 `_scratch/selftest_step3_derive.py`。

### 我自己检验脚本的一处错误（记录以备复核）
`ppc_m3.py` 初版在非匹配试次上直接传了 `z_N`，漏了坐标反射。HDDM 拟合用的是「正确界」坐标，
非匹配试次的正确界是下界，搬到物理按键界（上界=匹配键）时须取 `1 − z_N`。
修正后四格绝对误差从 **0.126 → 0.060**。**注意：这是检验脚本的错，不是拟合流程的错。**
（物理上两者表达同一份匹配键偏向：`z_phys = z_M = 1 − z_N` ⟹ `b = (z_M − z_N)/2`，与 step3 一致。）

### 验证
- 全部产物：`HDDM_Traces_Nonmatching/modelM3_{1..8}_{stats.csv,traces.npz,traces.pkl}` + `model_spec.json`（8 条）+ `all_groups_ddm_params.csv`
- 图：`3_Figures/HDDM_Results_Nonmatching/ddm_params_M3.png`
- 旧设定产物仍在 `HDDM_Traces_Nonmatching/_invalid_20260930_M0旧设定/`（25 个文件，作废保留）

### 未决
- **收敛诊断未做**：单链 3000/500。定稿前需升到配置 C 口径（4 链 × 8000/2000）并报 R-hat / ESS
- **逐组 CI 较宽**（每组仅 10–12 人）：结论应建立在「8/8 同号」上，跨组汇总而非单组显著性
- **遗漏仍未进似然**：PPC 的残留高估正确率即其代价；下一步是 §5 阶段 1–2
- 模型比较（M0/M1/M2）按用户决定暂缓

### 文件变更
- 修改: `1_Code/Python_HDDM_Nonmatching/step2_hddm_fit.py`（`deepcopy` 修复 + 调用点参数修正 + `single()` 归一化）
- 修改: `1_Code/Python_HDDM_Nonmatching/step3_extract_params.py`（`single()` 归一化 + `z(N)→z_trans(N)` 还原）
- 修改: `_scratch/selftest_step3_derive.py`（新增 `M3_list` 回归用例）
- 新增: `_scratch/ppc_m3.py`、`_scratch/docker_check_spec.py`、`_scratch/docker_smoke_m3.py`、`_scratch/docker_probe_derive.py`、`_scratch/docker_probe2.py`
- 新增（拟合产物）: `2_Data/Real_Data/HDDM_Traces_Nonmatching/modelM3_*`、`model_spec.json`、`all_groups_ddm_params.csv`
- 新增（图）: `3_Figures/HDDM_Results_Nonmatching/ddm_params_M3.png`
- 修改: `5_Reference/README.md`（§七）、`Log.md`（本条目）

---

## v0.15 (2026-10-01)

**责任人**：蔡振辛

> 本条目是 `5_Reference/02_方法学审查/路线B模型规格与遗漏建模路线_20260930.md` §5 **步骤 0** 的执行记录
> （四个阻断级错误：`v` 依 `condition`、消除遗漏伪造、`p_outlier` 归零、重生成 87 人数据）。

### 问题修复（本次主线：`1_Code/Python_HDDM_Nonmatching/` 的两处阻断级错误）

**修复 1｜模型设定与数据不相容**
- 旧：`depends_on={"v": "identity"}` —— 匹配与不匹配**共用同一个 `v`**，硬性推论 `P(正确|匹配) + P(正确|不匹配) ≡ 1`；实测（87 人）为 **1.458**（self 1.516 / stranger 1.395）
- 新：引入 **M0–M3 规格阶梯**（`--model`），默认 **M3** = 正确性编码 + `v` 按身份 + `z` 按 cell
  - 正确性编码使漂移方向随刺激自动翻转，两个正确率不再互补（1.458 才可被解释）
  - `z` 仍按按键编码，于是 `b = (z_匹配 − z_不匹配)/2`、`Δb = b_self − b_stranger`
- M0 保留可复现（旧结论存档），M1/M2 作为中间消融

**修复 2｜遗漏试次被伪造**
- 旧：`rt = deadline`、`response = 1 − Correct` ⇒ 遗漏恒为"错误侧"；实测 group3 有 **1978/5200 = 38.0%** 的试次被伪造
- 新：遗漏的 `rt` / `response` / `correct` 一律留空，只由 `omission` 标记；主文件改为 **Drop 口径**（有反应试次），并另存 `hddm_omission_group*.csv` 保留后续 omission-aware 似然所需的全部信息

**修复 3｜`p_outlier` 归零**（§5 步骤 0 第三项）
- `0.05` → **`0.00`**，对齐论文主口径配置 C。依据 v0.12 的判断：HDDM 的均匀污染分布与 OPN 遗漏项语义重叠，两者叠加会双重计入，接 OPN 前必须归零

### 工程加固
- `step1_prepare_data.py` 新增**永久化按键映射自检**：设计规则 vs 记录值逐行比对（这道检查正是查出 `EXP_data_group2_11.csv` 的那一个）。实测 45,240 行全部一致 ✅
- `generate_notebook.py` 重写：旧版把 step1/2/3 代码**整份复制**进 notebook，四处副本各自漂移且其中一段缩进已坏（会生成语法错误的 cell）。现改为 notebook 只调用脚本，**脚本为唯一事实来源**
- `step3_extract_params.py` 重写：按规格解释参数，新增 `Val` 类在后验 draws 上做代数运算，派生量 Δv / b / Δb **带正确的不确定度**；同时修掉旧版"用 v_self 的 CI 当 SPE_v 误差棒"的错误

### 数据变更
- `HDDM_Ready_Nonmatching/` 用 87 人重新生成（8 组有反应文件 + 8 组 omissions 文件，新列结构含 `correct` / `cell` / `deadline`）
- 旧迹线 25 个文件移入 `HDDM_Traces_Nonmatching/_invalid_20260930_M0旧设定/`（作废但保留，Step 3 的非递归 glob 不会再读到）

### 验证
- `step1_prepare_data.py` 实跑通过：87 文件 / 45,240 正式试次 / 遗漏 14,063（31.1%）/ 映射自检 100% 一致
- `_scratch/selftest_step3_derive.py`：用构造后验 draws 离线验证 M0–M3 四个规格的派生量，**全部通过**（含"无 traces 仅有 stats"的退化路径）
- 四个脚本 `py_compile` 全部通过
- **未启动 Docker**（按用户要求由其在容器内运行 Step 2）

### 未决
- **M3 全量拟合尚未运行**：需在 Docker HDDM 中执行 step2（建议先 `--groups 3 --draws 300` 冒烟）。跑出结果后 spec 文档 §2.2 的模型比较（M0–M3）即可落地
- 遗漏正式纳入似然（§5 步骤 1–4）仍未实施；阶段 1 的主口径已由 v0.12/v0.13 定为「解析 Wiener CDF + 论文 `ddm_opn.onnx` 独立校验」
- Step 3 的派生量自检只覆盖"解析代数"，尚未用真实后验做端到端验证（依赖上一项）

### 文件变更
- 修改: `1_Code/Python_HDDM_Nonmatching/step1_prepare_data.py`（重写）
- 修改: `1_Code/Python_HDDM_Nonmatching/step2_hddm_fit.py`（重写）
- 修改: `1_Code/Python_HDDM_Nonmatching/step3_extract_params.py`（重写）
- 修改: `1_Code/Python_HDDM_Nonmatching/generate_notebook.py`（重写）
- 修改: `1_Code/Python_HDDM_Nonmatching/Docker_Run_Nonmatching.ipynb`（重新生成）
- 修改: `1_Code/Python_HDDM_Nonmatching/README.md`（重写）
- 新增: `_scratch/selftest_step3_derive.py`
- 重新生成: `2_Data/Real_Data/HDDM_Ready_Nonmatching/`（16 个文件）
- 移动: `2_Data/Real_Data/HDDM_Traces_Nonmatching/*` → `_invalid_20260930_M0旧设定/`
- 修改: `5_Reference/README.md`（§七 待办：重生成/修正两项更新为完成状态）、`5_Reference/AGENTS.md`（§三 真实数据 88 → **87** 人）、`Log.md`（本条目）

---

## v0.14 (2026-10-01)

**责任人**：蔡振辛

### 新增方案
- **遗漏建模的完整落地操作手册**：把原「实施清单」（条目级表格）升级为**分步可执行路线**（`路线B模型规格与遗漏建模路线_20260930.md` §5，原 §5 顺延为 §6）
  - **步骤 0**：先修四个阻断级错误（`v` 依 `condition`、消除遗漏伪造、`p_outlier` 归零、重生成 87 人数据）
  - **步骤 1**：实现 `P_遗漏(θ,d)` 三选一 —— **A 解析 Wiener CDF（主口径）/ B `sim_utils` 查表 / C 论文 `ddm_opn.onnx`（独立校验器）**
  - **步骤 2**：**在 HDDM 的 `pm.Model` 上加一个 `pm.Potential`**（含伪代码骨架），而非用 PyMC 重写整套 DDM 似然；附两个必须先验证的 spike 点
  - **步骤 3**：三条硬约束（逐格 / 口径 / `T+200` 点质量）
  - **步骤 4**：三臂验收（Drop / Censor / Omission-aware）+ 四项判据
  - **步骤 5**：可选升级到塌缩边界（复用论文 ANGLE / WEIBULL 网络，但需先标定）
  - 附依赖关系图

### 关键澄清（对用户疑问的回应）
- **"接口"≠"模型没上传"**。三个 ONNX 均已上传且可运行；缺的是**使用说明**，具体为三件事：① 5 个输入的**顺序** ② 每个输入的**标度** ③ 输出的**语义**。三者已全部通过三轮实证确定（见 v0.13）。搞错的代价有实测数字：顺序错 → 输出无意义；标度错 → MAE 0.274；语义错 → MAE 0.75

### 文档一致性修复
- **发现并记录一处适用范围冲突**（按 `AGENTS.md` §四 规则 4 处理）：`AGENTS.md` §三 把「lapse 不建模」列为硬事实，但其三次否证针对的是**"机制化 lapse（`v←0`）"**，而论文用的是**"均匀 RT 分布混合"**——后者本项目从未测过。已在 `README.md` §五 新增「⚠️ 一处需要限定适用范围」小节
- 修正 `路线B模型规格与遗漏建模路线` 的章节编号重复（两个「## 6」）

### 文件变更
- 修改: `5_Reference/02_方法学审查/路线B模型规格与遗漏建模路线_20260930.md`（§5 重写为操作手册、§7 资产表更新、§8 可视化清单、编号修正）
- 修改: `5_Reference/README.md`（§五 新增 lapse 适用范围限定）
- 修改: `Log.md`（本条目）

---

## v0.13 (2026-09-30)

**责任人**：蔡振辛

### 新增方案
- **论文官方网络的可用性审计**：对本地副本 `D:\GitHub_programe\GitHub\opn`（上游 `github.com/Jasonleng/opn`）做资产盘点、接口反推与精度实测
  - **结论：可以直接用，且比自家 OPN 更准（MAE 0.0104 vs 0.0247，差 2.4 倍）**
  - 资产：`ddm_opn.onnx`(5维) / `angle_opn.onnx`(6维) / `weibull_opn.onnx`(7维) 三个网络可用；`runModel*.py` **不可运行**（依赖仓库中不存在的 `../network/**/*.jax`）；**无 LICENSE**
  - **最大价值在 ANGLE / WEIBULL**（阶段 3 塌缩边界），恒定边界阶段 1 用解析 CDF 即可

### 关键发现
- **接口无文档，靠三轮实证反推**（三次脚本均只读、可重跑）：
  1. **差值不变性**（利用 `F(d,t)=F(d−t)`）：槽 (3,4) 变化 **0.000161**，次优对是它的 130 倍 → `(t, deadline)` 位置确定；**输入未标准化**
  2. **相关性扫描**（12 种布局 × 输出变换）：`(v,a,z,t,dl)` 得 ρ=**0.958**，其余全部 ≤0.78 → 顺序与 `runModelDDM.py` 一致，但**输出语义相反**
  3. **标度搜索**：**`a/2`** 使 MAE 从 0.2736 → **0.0033**，ρ=**0.9970**
  - 最终契约：**输入 `(v, a/2, z, t0, deadline)`，输出 `exp(raw) = P(omission)`，batch 固定 1**
- **`a/2` 暴露上游仓库的内部不一致**：`runModelDDM.py` 给 ssms 仿真器与 CPN 传同一个 `a`；论文 Methods 却明写边界在 `±a`（分离度 = 2a）
- **独立复检**（20 组全新参数，确认非过拟合）：MAE **0.0055**、Pearson r **0.9996**、Spearman ρ **0.9981**

### 决策
- **阶段 1**：改用「解析 Wiener CDF（主口径）+ 论文 `ddm_opn.onnx`（独立校验器）」；自家 OPN 的"收窄先验重训"优先级**下调为备选**
- **阶段 3**：从"可选"**升级为强烈推荐**——直接用 `angle_opn.onnx` / `weibull_opn.onnx`，省掉自训 LAN+OPN 的全部工作
- **P0-1（numba bug）仍须修**：只要自家 OPN 还有被使用的可能，这个静默污染源就要堵上
- 新增五条使用条款 **P1–P5**（接口固化为 adapter、每次用前对账 MAE≤0.01/r≥0.99、不分发 ONNX、阶段 1 双实现互校、阶段 3 直用）

### 环境
- GitHub 直连仍不可用（DNS 失败），改用本地副本 `D:\GitHub_programe\GitHub\opn`
- 在 `1_Code/.venv` 安装 `onnxruntime 1.30.0`（用于接口验证与精度实测）

### 文件变更
- 修改: `5_Reference/02_方法学审查/路线B模型规格与遗漏建模路线_20260930.md`（新增 §4.6 官方网络审计，含 4.6.1–4.6.6）
- 新增: `_scratch/check_paper_repo_assets.py`、`_scratch/identify_paper_opn_layout.py`、`_scratch/identify_paper_opn_layout2.py`、`_scratch/identify_paper_opn_layout3.py`、`_scratch/verify_paper_opn_final.py`
- 修改: `5_Reference/README.md`（§三 补 §4.6）、`Log.md`（本条目）

---

## v0.12 (2026-09-30)

**责任人**：蔡振辛

### 新增方案
- **OPN 现状审计与接入似然的接口约定**：对照 Leng et al. *The Perils of Omitting Omissions*（本地 PDF 全文精读），系统审计 `1_Code/Python_for_Check/Omission/OPN_Training/`
  - 论文的三条接口契约：① LAN 只在无解析似然时才必需（恒定边界下解析似然等价）② OPN 输入 = `θ_SSM` + deadline，输出 = 遗漏对数似然 ③ lapse 是「均匀 RT 分布 `1/(2T)`」与 SSM 混合
  - **进度定位：原计划 Part 1–8，实际完成 Part 3–4，Part 5（联合似然）–Part 7（三臂对比）一行未写**
  - 产出 **C1–C8 八条可执行接口约定**（逐格而非逐块、参数口径三件套、求解器必须无梯度、门控只管 RT 不管遗漏、`p_outlier` 须归零等）
  - 关键修正：原计划「PyMC + NUTS」走不通（sklearn MLP 无梯度）；**在 `Python_HDDM_Nonmatching` 上挂 `pm.Potential` 优于用 PyMC 重写整套 DDM 似然**

### 问题修复（发现两处，均经实测确认）
- **🔴 P0-1｜numba 路径遗漏计数 bug**：`_simulate_ddm_batch_numba_kernel` 在**下边界命中**处 `omission_count += 1`，把正常反应计入遗漏
  实测同参数：vectorized **2.26%** vs numba **27.42%**，多算的 5032 恰为下边界命中数
  **当前潜伏**（系统 Python 无 numba，存档数据用的是正确路径：随机 25 组重算差值均值 +0.0001）**但已上膛**——`1_Code/.venv` 装着 numba 0.65.1，README 还"强烈推荐"装它
- **🔴 P0-2｜训练先验零膨胀 → 项目关心区系统性低估**：56.6% 训练样本落在 `y<0.01` 区，导致报告的 test R²=0.986 主要是"零区蒙对"
  - 分区精度：`y<0.01` 区 MAE 0.0046；**项目关心的 `0.2–0.8` 区 MAE 0.032（7 倍）**
  - 在 6 个真实条件上误差**几乎全为负**（g7 self −0.051、g4 stranger −0.044、g5 stranger −0.031）
  - OPN vs 仿真真值 MAE = 0.0224，约为蒙特卡洛噪声底（0.0071）的 3 倍 → 属真实模型误差

### 附带发现
- 🟠 `plot_training_diagnostics` 是坏代码（传 `opn=None, scaler=None` 必抛 AttributeError；主入口用的是另一个函数，其 try/except 兜住了）
- 🟠 **论文的 lapse 形式本项目从未测过**：项目三次否证的是"机制化 lapse（v←0）"，论文用的是"均匀 RT 分布混合"，两者不同。而 g3 的遗漏缺口（观测 .386 vs 仿真 .165）恰是论文声称 lapse 混合能处理的那类问题 → 应作为并列模型臂纳入
- 🟡 `Python_HDDM_Nonmatching` 用 `p_outlier=0.05`，与配置 C 的 0 冲突；且 HDDM 的均匀污染分布与 OPN 遗漏项语义重叠，叠加会双重计入 → 接 OPN 前须归零

### 验证
- `_scratch/check_opn_data_provenance.py`（只读）：判定存档训练数据来自正确代码路径，差值均值 +0.0001 / 标准差 0.0021
- `_scratch/check_opn_interface_fitness.py`（只读）：分区精度报告 + 6 个真实条件上 OPN/仿真/观测三方对比（仿真真值用 60,000 试次）
- 论文全文抽取至 `_scratch/omission_paper.txt`（21 页 / 44,873 字符），便于后续复核引用

### 未决
- 阶段 1 的遗漏概率用**重训的 OPN** 还是**`sim_utils` 网格+插值查表**（后者可逐点对账，无循环论证；OPN 的价值在阶段 3 塌缩边界才真正体现）
- 是否纳入论文式 lapse 混合（需先跑模型比较）

### 文件变更
- 修改: `5_Reference/02_方法学审查/路线B模型规格与遗漏建模路线_20260930.md`（新增 §4.5 OPN 现状审计，含 4.5.1–4.5.7 七个小节）
- 新增: `_scratch/check_opn_data_provenance.py`、`_scratch/check_opn_interface_fitness.py`、`_scratch/omission_paper.txt`
- 修改: `5_Reference/README.md`（§三 规格文档条目补 OPN 审计）、`Log.md`（本条目）

---

## v0.11 (2026-09-30)

**责任人**：蔡振辛

### 数据变更
- **剔除被试 `EXP_data_group2_11.csv`**（原因：中途实验卡死、重新进入后按键映射记录错误，`CorrectKey` 100% 落在错误模式上）
  - 两份副本一并移出数据树：`UnExtact/raw/` → `Excluded/`；`UnExtact/emp_data/` → `Excluded/EXP_data_group2_11.emp_data_copy.csv`
  - 可用被试 **88 → 87**；正式试次 45,760 → **45,240**；四格各 11,310 试次（仍完全平衡）
  - 新增 `2_Data/Real_Data/Excluded/README.md`（剔除依据、影响范围、恢复方式、下游同步清单）；`UnExtact/README.md` 顶部加警示
- 87 人口径下重算 §3 全部描述统计与 SDT 数字，已回填 `生成模型编码约定审查_20260930.md`

### 新增方案
- **路线 B 模型规格**：新建 `5_Reference/02_方法学审查/路线B模型规格与遗漏建模路线_20260930.md`
  - 逐试次生成规则（身份 × 刺激 → `v` 按正确性编码、`z` 按按键编码、`μ = v × sign(S)`）
  - 完整参数表 + **四个必定的参数化选择**：身份项加性、`Δz` 取常数、**`z0` 必须自由（不能钉在 a/2）**、`Δa`/`sv` 由模型比较决定
  - `Δv`/`Δz` 分离公式：`(SPE匹配 ± SPE不匹配)/2`（代入数据得 证据 ≈ +6.4 pt、偏向 ≈ +7.8 pt）
  - M0–M5 逐层消融清单 + 四格 PPC 验收标准
  - **落地成本极低**：`sim_utils.simulate_trials` 已支持逐试次 `v`，刺激编码**零改动**即可实现

### 问题修复（发现两处既有错误，均为阻断级）
- **`Python_HDDM_Nonmatching` 的模型设定与数据数学上不相容**
  `depends_on={"v":"identity"}` 使匹配与不匹配共用同一个 `v`，其硬性推论是 `P(正确|匹配) + P(正确|不匹配) ≡ 1`；
  实测（87 人）为 **1.458**（self 1.516 / stranger 1.395）。偏离 0.46，远超估计噪声。
  → 必须改为 `v` 依 `condition`，或改用刺激编码。复核脚本：`_scratch/check_single_v_consistency.py`
- **遗漏试次被伪造为"恰在 deadline 按了错误键"**
  `step1_prepare_data.py` 对遗漏行设 `rt = deadline`、`response = 1 − Correct`（恒为错误侧）。
  group3 实测 1978/5200 = **38.0%** 的试次 `rt` 精确等于 0.630 s 且方向恒为错。
  → 比"忽略遗漏"更严重（反向注入偏差）。两次拟合（匹配版恒错 / 不匹配版恒按错键）的遗漏口径还互不相同，跨版本比较本身也不成立。

### 遗漏建模路线（四阶段）
- 盘点更正：**OPN 早已训练完成**（`2_Data/Generate_Data/OPN_Training/opn_model.joblib`，fast 模式，5 特征，**test R² = 0.986 / MAE = 0.017**，2026-07-21）；缺的是**接入似然**，不是训练
- 关键判断：恒定边界 DDM 的遗漏概率有解析式（Wiener 首达时 CDF），或可用**自家仿真器预计算查表**——两者都可与 `sim_utils` 逐点对账。**OPN 真正被需要的地方是阶段 3 的塌缩边界**（ANGLE / WEIBULL，post-deadline 质量无解析式）
- 四阶段：0 deadline 口径修正（已完成，遗漏率 MAE 0.072）→ 1 遗漏进似然 + 三臂对比（Drop / Censor / Omission-aware）→ 2 补 `T+200` 点质量项（观测 RT = max(τ, T+200)）→ 3 塌缩边界 + LAN/OPN（可选）

### 验证
- `_scratch/check_nonmatch_quality.py`：剔除后 87 人全部通过映射一致性检查，四格平衡，`Correct` 列零冲突
- `_scratch/check_single_v_consistency.py`：单 `v` 设定的可证伪推论（两正确率之和 = 1）被否证，偏离 +0.458
- 本轮只出方案，未做任何代码改动；两项修复见下方"问题修复"

### 未决
- 是否将遗漏模型升级到塌缩边界（需先跑 M0–M5 与三臂对比再定）
- `Δz` 是否需要随 P/T/W 变化（建议交由 AutoRA 的设计优化回答，而非现在拍函数形式）

### 文件变更
- 新增: `5_Reference/02_方法学审查/路线B模型规格与遗漏建模路线_20260930.md`
- 新增: `2_Data/Real_Data/Excluded/README.md`
- 新增: `_scratch/check_single_v_consistency.py`
- 移动: `EXP_data_group2_11.csv`（raw 与 emp_data 两份 → `2_Data/Real_Data/Excluded/`）
- 修改: `2_Data/Real_Data/UnExtact/README.md`、`5_Reference/02_方法学审查/生成模型编码约定审查_20260930.md`（87 人口径回填）、`5_Reference/README.md`（§三、§七）、`_scratch/check_nonmatch_quality.py`、`Log.md`（本条目）

---

## v0.10 (2026-09-30)

> ⚠️ 本条目中的核查数字为 **88 人**口径；v0.11 已剔除 G2-11，改用 **87 人**。差异极小（Δd′ 0.42→0.41、Δc −0.23→−0.24），不改变任何结论。

**责任人**：蔡振辛

### 新增功能
- **生成模型编码约定审查**：新建方法学文档，系统审视 `S2 gen_data_jh.ipynb` 的整体思路（不改参数）
  - 定位出三个**未声明的隐含约定**：证据在 `0↔a` 间累积且 `response=1/2` ⇒ **响应编码**；`evidence = a/2` ⇒ **起点 z ≡ a/2**；`conditions` 只有身份、无刺激 ⇒ **只覆盖匹配条件**
  - 论证核心问题：SPE 的两套机制解释（H1 证据优势 Δv / H2 匹配键偏向 Δz）在"只跑匹配试次"的数据上**预测完全相同**，只有不匹配试次能让二者反号分离
  - 给出三条修复路线（A 最小改动只声明 / **B 全 2×2 + stimulus coding（推荐）** / C 响应编码拆四格），并指明仓库已有配套资产 `1_Code/Python_for_Check/ddm_stim_coding/`
  - 附带指出三处与参数无关的思路问题：循环论证定位、遗漏的"丢弃+重采样"改变分布、身份效应只被允许进入 `v`（宜改加性）
- **不匹配试次入库质量核查（一手数据）**：88 名被试 / 45,760 个正式试次，逐文件比对记录 `CorrectKey` 与编号规则推导值
  - 质量结论：**87/88 完全一致**；`Correct` 列与 `(Response == CorrectKey)` 0 冲突；`Response` 无脏值；四格各 11,440 试次**完全平衡**
  - 异常 **1 例**：`EXP_data_group2_11.csv`（G2·被试11·mod3）理论应为 SAME、实为 ALT，**100% 反转**（与 `刺激呈现期按键无法记录_原因排查与结论.md` 早前记录一致）
- **SPE 的 d′/c 分解（关键发现）**：合并口径下，自我优势**同时存在于两条通道**
  - 四格正确率：匹配·自我 80.85% / 匹配·陌生人 66.57%（+14.3 pt）；不匹配·自我 62.33% / 不匹配·陌生人 63.09%（−0.8 pt）
  - 信号检测论：**Δd′ = +0.42（辨别力更高）、Δc = −0.23（更偏向匹配键）**；口径 B（遗漏算作未按匹配键）为 Δd′ = +0.29、Δc = −0.18，方向不变
  - 结论：`z ≡ a/2` 的生成器**结构性无法表达**其中约一半的效应，故不匹配列不是"锦上添花"而是必需

### 验证
- 核查脚本 `_scratch/check_nonmatch_quality.py` 为**只读**，直接读 `2_Data/Real_Data/UnExtact/raw/` 原始 CSV，未引用任何中间产物，可随时重跑核对
- 逐被试再平均的 `d′`（口径 A：自我 1.477 / 陌生人 0.938）经确认被天花板效应放大，文档中已标注**不得单独引用**，统一以合并口径为准
- 遗漏率约 30% 且自我低于陌生人（匹配列 28.1% vs 32.7%）：口径 A/B 的差异全部来自这一点，已在文档 §3.4 作为限定条件列出

### 决策与未决
- **决策**：本轮**不改生成模型代码**，仅出方案与证据；修复路线以路线 B（stimulus coding）为推荐，待确认后实施
- **未决**：`EXP_data_group2_11.csv` 是剔除还是按实际按键规则重算
- **未决**：不匹配列纳入正式建模的时点与遗漏（第三类反应）的建模方式

### 文件变更
- 新增: `5_Reference/02_方法学审查/生成模型编码约定审查_20260930.md`
- 新增: `_scratch/check_nonmatch_quality.py`
- 修改: `5_Reference/README.md`（§三 文档清单、§七 待办）
- 修改: `Log.md`（本条目）

---

## v0.9 (2026-09-30)

**责任人**：蔡振辛

### 新增功能
- **库级运行时架构分析 + 交互式架构图**：用 archify v3.0.1 生成本库高层运行时架构图，单文件 HTML 交付（777 KB，离线可开、深浅主题切换、可搜索/导出 PNG/SVG/WebM）
  - 规范源文件与产物：`.archify/architecture-spe-runtime-20260930-122446/candidate.json` + `spe-runtime.html`
  - **11 个核心组件**：被试 / Psychtoolbox 实验程序 / SPE Database / 真实行为数据 / HDDM 数据准备 / HDDM 层次贝叶斯拟合 / DDM 参数估计 / GP 残差代理模型 / DDM 仿真引擎 / 验证链 / 候选设计点
  - **一条加粗主路径（闭环）**：实验采集 → 真实数据 → HDDM 三步 → GP 代理 → DDM 仿真 → 验证 → 候选设计点 → 建议下一轮实验
  - **三个信任边界**（虚线/隔离区）：实验采集环境（外部输入）· Docker 容器（dockerHDDM 隔离执行）· 本地分析环境（受控）
  - 4 张说明卡片：主业务路径 / 外部依赖与环境 / 关键产物与一键复现 / 设计取舍
  - 每个组件均附"仓库文件 + 行号"证据引用，绑定 revision `6d78a937`

### 环境与工具链（本次踩坑，已解决）
- **GitHub 直连不可用**（DNS 解析失败）→ 改用 jsDelivr 拉取 `archify.zip` 安装到 `~/.trae-cn/skills/archify`；未使用 `npx skills add`（其交互式安装在本环境会挂起）
- **archify 校验要求证据文件必须存在于 pinned revision**：首版候选引用了被 `.gitignore`（第 15 行 `/4_Reports/Reference`）忽略的文档 → validate 门报 `repository-evidence/file-missing`；改为引用**已提交**的 `spe_database_analysis.py` 后通过
- **本机无 Chrome/Chromium**：browser-check 被跳过（exit 2）→ 设置 `ARCHIFY_CHROME` 指向 Playwright 的 Chromium（`%LOCALAPPDATA%\ms-playwright\chromium-1228\chrome-win64\chrome.exe`）后全部通过

### 验证
- `archify finalize` 四道门全部通过：validate / deliver / check / browser-check = pass，0 诊断
- `visual-check`：containment / readability / viewerChrome / themeStates / captures 均 pass；生成 4 张截图（1440×900、2048×1320 × 深浅），已人工目视复核：无标签重叠、无连线交叉、主路径为绿色加粗闭环

### 文件变更
- 新增: `.archify/architecture-spe-runtime-20260930-122446/`（candidate.json、spe-runtime.html、finalize / browser-check 回执、visual-check 截图 4 张）
- 修改: `Log.md`（本条目）

---

## v0.8 (2026-09-28)

**责任人**：蔡振辛

### 问题修复（v0.7 引入的"一进试次就崩溃"）
- **现象**：`Exp_Design_Formal` 跑到第一个试次的 `checkEscape()` 即报
  `错误使用 KbName / Key name "esc" not recognized`，整场实验在正式试次开始前退出。
- **根因**：v0.7 在文件开头加了一句 `KbName('UnifyKeyNames')`。本机 PTB 3.0.19 实测：
  开启"统一键名"后**小写 `'esc'` 立即变成无效键名**（只认 `'ESCAPE'`/`'escape'`），
  而本程序其余各处仍按未开启时的命名方案书写（`'esc'` / `'return'` / `'space'`）→ 第一个
  `checkEscape` 直接抛错。
- **同源印证**：这正是 `Exp_Design_Formal_v2.m` 当初"无法进入正式试次、txt 只有表头"的真正原因
  （v2 同样同时使用了 UnifyKeyNames + `KbName('esc')`），**与 KbQueue 无关**。
- **实测数据（本机 PTB 3.0.19，`matlab -batch`）**：

  | 键名 | 未开启 UnifyKeyNames | 开启后 |
  |---|---|---|
  | `'esc'` | 27 ✓ | **报错** |
  | `'ESCAPE'` | 报错 | 27 ✓ |
  | `'return'` / `'space'` / `'f'` / `'j'` | ✓ | ✓ |

  反向查询 `KbName(70)`→`'f'`、`KbName(74)`→`'j'` 在两种方案下完全一致，故 f/j 判定不受影响。

### 修复内容
- **撤销** `KbName('UnifyKeyNames')`，回到原版（即采集 88 人数据时）的命名方案；
  并在该位置留下醒目注释，防止以后再次加回。
- **加固** `checkEscape`：Esc 键码用 `persistent` 只解析一次，先试 `KbName('esc')`、
  失败再试 `KbName('ESCAPE')` —— 对两种命名方案都兼容，即使日后有人重新打开 UnifyKeyNames 也不会再整场崩溃。

### 验证
- `matlab -batch checkcode`：0 语法错误（仍为那 4 条既有无害告警）
- `matlab -batch` 实测修复后的键盘路径（无需开窗）：`KbName('esc')=27`、`KbCheck` 正常返回 256 长度
  `keyCode`、`checkEscape` 判定表达式求值成功、`KbName(70)='f'`、`KbName(74)='j'`、
  `KbName('return')=13`、`KbName('space')=32` → ALL_OK

### 另注（非阻塞，属环境问题）
- 该机运行时 PTB 报 `beamposition timestamping computed an impossible stimulus onset value`，
  随后 PTB **自动关闭高精度时间戳**、改用 VBL 时间戳（实测 164.87 Hz，接近系统报告的 165 Hz）；
  另有 DWM 合成器开启、Windows 11 不受支持、`libptbdrawtext_ftgl64.dll` 缺失（中文回落 GDI 渲染）等提示。
  本次均未导致中断。若需更稳的同步，可用 `ptb_switch_screen('light')`，或把
  `Screen('Preference','SkipSyncTests',0)` 改为 `1`（跳过同步自检，但同样会放宽时间精度保证）。

---

## v0.7 (2026-09-28)

**责任人**：蔡振辛

### 问题修复（正式采集程序 `Exp_Design_Formal.m`）
- **刺激呈现期/掩蔽期按键被整题丢弃**：旧版只在"掩蔽结束后的空白屏"里用 `KbCheck` 轮询，
  刺激呈现期(T)与掩蔽期(200 ms)按下的键根本不会被读取 → 表现为漏答或 RT 偏大。
  现改为在 **刺激期 / 掩蔽期 / 反应窗口** 三段全程轮询键盘，取最早的 f/j 按键作为反应。
- **W 口径错误**：旧版 deadline = `onset + T + W`，等价于"W 从刺激结束起算"。
  现修正为 **`deadline = stimulusFlipTime + W`**（W = 自刺激 onset 起算到最晚可反应时刻），
  RT 口径不变 = 按键时刻 − 刺激 onset。条件表数值按要求**保持不变**，故各组窗口绝对时长较旧版各短 T。
- **漏答被误记为错误**：旧版 `response` 初值为 `NaN`，而 `isempty(NaN)` 恒为 false，
  使漏答落到 `strcmp` 分支被记成 `Correct = 0`（错误）。现改用 `isnan(response)` 判断，
  漏答记为 `Correct = NaN`；`Response` 列仍沿用 `char(NaN)` 写法（CSV 中为缺失/NA），与旧数据一致。
- **`checkEscape` 缺陷**：按 Esc 时 `sca` 关屏后脚本仍继续执行，后续 `Screen` 调用接连崩溃；
  现补 `error()` 干净终止。
- **弃用 KbQueue**：`v2` 的 KbQueue 方案在本机运行时"无法进入正式试次"（数据文件只有表头）。
  本次回到原版的 `KbCheck` 轮询方案（最小改动、零外部依赖）。
  ~~顺手加 `KbName('UnifyKeyNames')` 统一键名~~ → **这一行是错的，已在 v0.8 撤销，它才是真正的崩溃源**。
- 新增启动自检：`W <= T + 200 ms` 时直接报错（当前 9 组均满足；**组 1 掩蔽后仅剩 70 ms 可按键**）。

### 功能完善
- `maskDuration` 由试次循环内的局部常量提到文件开头，供自检与练习/正式两段循环共用。

### 文件变更
- 修改: `1_Code/Experiment/exp_matlab/Exp_Design_Formal.m`（外层唯一可运行程序）
- 归档: `Exp_Design_Formal_v2.m` → `test/Exp_Design_Formal_v2.m`；修改前的 v1 备份为 `test/Exp_Design_Formal_v1.m`
- 修改: `1_Code/Experiment/exp_matlab/主试培训手册_Exp_Design_Formal.md` → v1.2（同步时间轴、W 口径、主试话术与核对清单）
- 待办: 手册 Word 版 `主试培训手册_Exp_Design_Formal.docx` 尚未同步，需人工重导

### 验证
- `matlab -batch checkcode` 通过：0 语法错误，仅 4 条既有无害告警（`isTestMode` 死分支 + 3 条预分配提示）
- 用本机 MATLAB 实测"漏答 → 表格赋值 → fprintf → writetable"全链路：
  初值若写成 `''`（0×0 char）会**直接报错**（表格元素宽度不符），故最终保留 `NaN` 初值 + `isnan` 判据
- 未做真机 PTB 运行验证（需显示器与 GStreamer 运行环境）

### 注意（数据可比性）
- 新口径下 RT 下限 ≈ 0（抢按被如实记录），而旧版数据 RT 下限恒为 `T + 200 ms`
  → **新旧数据在 RT 下限上不可直接混用**；若需对齐，分析时按 `RT < T+200ms` 剔除抢按。
- `Correct` 列：旧数据把漏答记成 `0`（上述 bug），新数据记为 `NaN`。若下游脚本按 `Correct` 直接算正确率，
  请注意旧数据需先按 `RT` 缺失剔除漏答（现有 `exp_Check` 审计脚本本就如此处理，不受影响）。

---

## v0.6 (2026-09-27)

**责任人**：蔡振辛

### 新增功能
- **三维地形响应面配图**：新增 `1_Code/Animation_Manim/make_terrain_figures.py`，一键生成 6 张 4K 静态配图
  - `01_主图_W600_纯地形.png` — W = 600 ms 截面的三维响应曲面（起伏 1.78）
  - `02_主图_W600_叠加σ透明度.png` — 同一地形叠加 σ 透明度调制
  - `03_对比_W800_现用截面.png` — 对照现有视频用截面（起伏仅 0.42）
  - `04_真实拟合ℓ0.22.png` — ℓ 取项目真实拟合值附近
  - `05_标注版_观测点与高不确定区.png` — 标注 G3/G4 观测点与高 σ 区域
  - `06_侧视角_起伏轮廓.png` — 低视角突出峰谷
- 输出目录：`3_Figures/Animation/terrain_figures/`

### 关键分析结论
- **现有 S6/S7 热力图"缺乏视觉冲击力"的根因是截面选错，不是画法问题**。实测各截面曲面起伏（μ 极差，基准：6 个观测值极差 = 0.97）：

  | 截面 | ℓ=0.22 | ℓ=0.45 | ℓ=1.20 | 观测点数 |
  |:---|:---:|:---:|:---:|:---:|
  | **W = 600**（G3 −0.22 / G4 +0.75） | 1.35 | **1.78** | 1.85 | 2 |
  | W = 800（G7 +0.44 / G8 +0.38） | 0.45 | 0.42 | 1.50 | 2 |
  | W = 1100 | 0.72 | 1.15 | 0.88 | 1 |
  | W = 1500 | 0.69 | 0.73 | 0.48 | 1 |
  | (T,W) @ P=120 | 1.39 | 2.28 | 2.19 | 4 |

  W = 800 只有两个同号观测点，曲面在数学上就不可能起伏。
- **不得靠调大 ℓ 制造起伏**：ℓ = 1.2~1.5 虽然起伏更大（1.85），但 σ 反而更低（0.85），属于"自信的外推"，与 S6 已建立的"6 个点撑不起三维空间"矛盾。
- **解法**：面片不透明度按 σ 调制，高 σ 区域淡出成幽灵——既有冲击力又不失真。

### 性能实测
- 三维曲面构造：**3.8 s / 个**（52×42 = 2184 面片）
- 动画逐帧渲染：480p15 与 1080p60 **均为 0.45 s/帧** → 瓶颈是三维投影/几何计算，与分辨率无关
- 推论：渲染时间只跟帧数走，1080p60 下 1 秒视频 ≈ 27 秒渲染；单曲面无法逐帧重建，W 滑动需预计算切片后 `Transform`

### 问题修复（Manim API）
- `ManimColor` 不支持按 hex 切片取值 → 改用 `ManimColor.to_rgb()`
- 三维坐标轴本身会被曲面遮挡 → 改用 `Line3D` 画外沿包围盒线框；刻度值写进底部图例，避免 3D 标签与图例碰撞

### 文件变更
- 新增: `1_Code/Animation_Manim/make_terrain_figures.py`
- 新增: `3_Figures/Animation/terrain_figures/`（6 张 4K PNG）
- 说明: 主视频暂未改动，等待确认后再决定是否并入

---

## v0.5 (2026-09-27)

**责任人**：蔡振辛

### 新增功能
- **动画演示补齐后 5 幕**，形成完整 9 幕成片 `GP_Demo_1080p60.mp4`（约 4 分 19 秒）
  - **S4 核函数 length_scale**：滑杆连续拖动 ℓ（0.25 → 2.0），后验曲线束与 ±2σ 带实时重算
  - **S5 升维到三维**：在三维设计空间中切出 W = 800 ms 的 (P, T) 截面，再"潜入"截面切换为二维视图
  - **S6 真实数据接入**：以 6 组真实 SPE_v 为观测值的响应面热力图 + 真实 LOCV 限制说明
  - **S7 从拟合到决策**：同一截面把底色换成 σ 不确定度雾，标出高不确定区与真实 Top 候选点（P=0, T=500, W=300）
  - **S8 收尾**：(P,T,W) → Sigmoid 先验 → GP 残差 → DDM 参数 → 行为数据的架构图

### 功能完善
- `common.py` 新增工具：PTW 归一化、多维 RBF 核 GP 回归、响应面热力图、σ 不确定度雾、matplotlib 等值线提取、色标、真实 LOCV 指标读取
- `build_video.py` 场景列表扩展为 9 幕
- S3 结尾调整：σ 插图与标注在结论出现前淡出，使 S2→S3→S4 连续拼接无跳变
- S5→S6、S6→S7 的画面状态精确对齐，已逐帧验证拼接处一致

### 问题修复（Manim API 适配）
- `ImageMobject` 的 `width` / `height` 属性是**等比缩放**，无法分别对齐两个方向 → 改用 `stretch_to_fit_width` / `stretch_to_fit_height`
- `ImageMobject` 不是 VMobject，**不能放入 `VGroup`** → 改用 `Group`
- `add_fixed_orientation_mobjects` **必须逐个对象传入**；传 VGroup 会以整体中心定向，导致文字错位与倾斜
- `csv.DictReader` 读出的值都是字符串，格式化前必须转 `float`
- 渲染被中断会留下损坏的分片缓存，导致后续 `InvalidDataError` → 清理 `partial_movie_files` 后恢复（已写入 `build_video.py` 文档字符串）
- 成片时序核对不能用 `av` 的 `seek()`（定位不准）→ 改为顺序解码定位

### 学术诚信说明（重要）
- S5–S7 的响应面是**教学示范**：为让画面可读，把 GP 直接建在 SPE_v 上并取 ℓ = 0.45；项目正式模型拟合的是 **Sigmoid 预测的残差**，ℓ 由边际似然优化到 0.16 ~ 1.78。此说明已写入 S4 页脚、S6 结论以及 S6/S7 右下角脚注
- S4 的 ℓ 取值范围取自 `step4_gp_sigmoid_model_canonical4.pkl`，S7 的候选点取自 `step6_candidate_design_points.csv`，S6 的 LOCV 指标取自 `canonical4_summary.json`——均为项目真实结果，动画中无硬编码

### 文件变更
- 新增: `1_Code/Animation_Manim/scenes/s4_kernel_length_scale.py`、`s5_higher_dimension.py`、`s6_response_surface.py`、`s7_decision.py`、`s8_closing.py`
- 修改: `1_Code/Animation_Manim/common.py`、`build_video.py`、`scenes/s3_gp_posterior.py`
- 更新: `3_Figures/Animation/GP_Demo_1080p60.mp4`、`3_Figures/Animation/GP_Demo_preview480p.mp4`
- 更新: `.trae/documents/manim_gp_animation_design.md`

---

## v0.4 (2026-09-27)

**责任人**：蔡振辛

### 新增功能
- **Manim 动画演示系统**：用 3Blue1Brown 风格的动画讲解高斯过程（GP）在本项目中的角色，面向组会汇报，让人直观理解"数据稀疏 → GP 用不确定性回答未知区域 → 不确定性指导下一轮实验"这条主线
- 新增 `1_Code/Animation_Manim/`：
  - `common.py` — 共享模块（配色、中文字体、真实数据加载、手写 RBF 核 GP 数学）
  - `scenes/s0_title.py` — S0 开场标题与核心问题
  - `scenes/s1_design_space.py` — S1 三维设计空间散点（6 个真实条件 + 未测量区域）
  - `scenes/s2_gp_prior.py` — S2 GP 先验（一族函数 + ±2σ 不确定带）
  - `scenes/s3_gp_posterior.py` — S3 条件化后验（曲线束收窄 + σ(x) 插图）
  - `build_video.py` — 一键「渲染 4 幕 + 拼接为单视频」，支持 `--quick` 出 480p 预览
- 输出视频：`3_Figures/Animation/GP_Demo_1080p60.mp4`（约 2 分钟）与 `GP_Demo_preview480p.mp4`
- 新增独立渲染环境 `.venv-manim`（Python 3.12 + Manim Community 0.21.0），与项目主环境 `.venv`（3.14）隔离

### 功能完善
- 动画中的 6 个观测点直接读取 `2_Data/Generate_Data/GP_Sigmoid_Canonical4/input_conditions_g3g8_canonical4.csv`，与主线分析口径一致（G3–G8，G1/G2 因遗漏率过高已排除）
- 新增设计文档 `.trae/documents/manim_gp_animation_design.md`：含 9 幕完整分镜（MVP 4 幕 + 后续 5 幕）、数据接入方式、风险规避、验收标准与实施偏差记录
- S2 与 S3 的画面状态精确对齐，两幕拼接处无跳变

### 问题修复（环境适配）
- **LaTeX 不可用**：本机 TeX Live 2025 缺 `standalone.cls`，导致 MathTex 编译失败。改为全部使用 `Text` + Unicode（μ、σ、→）渲染
- **无需安装 ffmpeg**：确认 Manim 0.21 内置 PyAV 编码器，不再依赖外部 ffmpeg 二进制
- **视频拼接**：逐帧重编码会因时间基不匹配报 EINVAL；改用 concat 分离器做流拷贝（Manim 内部同款方案），无损且更快
- **渲染缓存损坏**：中断渲染会留下不完整的分片缓存，导致后续 `InvalidDataError`。清理 `media/videos/*/1080p60/partial_movie_files` 后恢复

### 文件变更
- 新增: `1_Code/Animation_Manim/`（`common.py`、`manim.cfg`、`build_video.py`、`scenes/s0_title.py`、`scenes/s1_design_space.py`、`scenes/s2_gp_prior.py`、`scenes/s3_gp_posterior.py`）
- 新增: `3_Figures/Animation/GP_Demo_1080p60.mp4`、`3_Figures/Animation/GP_Demo_preview480p.mp4`
- 新增: `.trae/documents/manim_gp_animation_design.md`
- 修改: `.gitignore`（新增忽略 `.venv-manim/` 与 `Animation_Manim/media/`）

---

## v0.3 (2026-05-26)

### 问题修复
- **修复 Screen.mexw64 加载失败 (找不到指定的模块)**：
  - 根因：`LexActivator.dll`（Psychtoolbox 许可证管理 DLL）缺失。该 DLL 是 Screen.mexw64、WaitSecs.mexw64、GetSecs.mexw64 等所有 MEX 文件的静态导入依赖
  - 原因：用户使用的 `Psychtoolbox-3-master` 是 GitHub 开发者源代码仓库，不含 `LexActivator.dll` 商业组件
  - 下载了 LexActivator-Win.zip (v3.31.2) 并提取 `LexActivator.dll` (vc14/x64) 至项目目录
  - 更新 `setup_paths.m` 为完整自动化配置脚本（5步：确认目录→安装DLL→添加路径→配置运行时→保存路径）

### 功能完善
- `setup_paths.m` 现在自动处理 LexActivator.dll 的安装（优先本地复制，备选网络下载 `downloadlexactivator`）
- 脚本自动运行 `PsychStartup` 将 PsychPlugins 目录添加到系统 PATH，确保 MEX 文件能找到运行时 DLL

### 文件变更
- 修改: `1_Code/Experiment/exp_matlab/setup_paths.m`
- 新增: `1_Code/Experiment/exp_matlab/LexActivator.dll`

---

## v0.2 (2026-05-26)

### 新增功能
- 创建 `setup_paths.m` 环境配置脚本：一键将 Psychtoolbox-3 添加到 MATLAB 搜索路径并持久化保存

### 问题修复
- 确认 `Screen` 报错根因：MATLAB R2023b (E:\matlab2023b) 已安装，Psychtoolbox-3 已下载至 `D:\学习\Coding Learning\Matlab\Psychtoolbox-3-master\`，但未加入 MATLAB 搜索路径
- 确认 Psychtoolbox MEX 文件完整：Screen.mexw64、PsychHID.mexw64、GetSecs.mexw64、WaitSecs.mexw64 等均存在

### 功能完善
- 提供一键配置脚本 `setup_paths.m`，用户首次使用时运行一次即可永久配置环境

### 文件变更
- 新建: `1_Code/Experiment/exp_matlab/setup_paths.m`

---

## v0.1 (2026-05-26)

### 新增功能
- 创建 `EXP_NEW.m`，基于 `experiment_formal_newcon.m` 重命名并修复后的正式实验脚本

### 问题修复
- **Psychtoolbox 缺失检测**：脚本开头新增 `exist('Screen', 'file')` 检查，若 Psychtoolbox-3 未安装或不在 MATLAB 路径中，给出明确的中文错误提示和安装指引
- **checkEscape() 函数缺陷修复**：原函数调用 `sca` 关闭窗口后脚本仍继续执行，导致后续 `Screen()` 调用全部崩溃。修复后增加 `error()` 终止脚本，干净退出实验

### 功能完善
- 保留原 `experiment_formal_newcon.m` 的 9 组实验条件（conditions 1-9），支持 groupID 1-9

### 文件变更
- 新建: `1_Code/Experiment/exp_matlab/EXP_NEW.m`

---

