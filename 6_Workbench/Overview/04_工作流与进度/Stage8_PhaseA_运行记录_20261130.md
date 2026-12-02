# Stage 8 Phase A 运行记录（2026-11-30）

## 口径

- **正式口径决定**：M-T3 为主参数模型；M-T1 先作可识别性诊断，不预设完整 M-T1/M-T3 ELPD 比较。
- 样本：当前主分析 **29 人**（G1 8 / G2 6 / G3 8 / G4 7）。
- 排除：G3_S1，依据 2026-10-24 已存在的事前质量硬阈值。
- 模型：M-T1、M-T3 各自独立 fit-only。
- 配置：`n_em=12`、`n_x=81`、`n_draws=50`、analytic Louis Hessian、`n_ppc=0`。
- P 修正：组内令 `β_P=β_SP=0`，避免固定 P 项被 `d_ref` 吸收；不把本步解释为组间 P 斜率已完成。
- **明确不运行**：PSIS-LOO、ELPD、M-T1/M-T3 模型比较、M-T1 PPC。

## 执行入口

```powershell
python -X utf8 -u 1_Code\Experiment\stage8_phase_a.py `
  --out 2_Data\Real_Data\New_Design\_pipeline\stage8_phase_a `
  --workers 8
```

当前后台 PID：**60636**（启动于 2026-11-30 19:32:52）。

产物：

- `status.json`：8 个 group×model 任务状态
- `status.html` / `status.md`：Phase A 实时看板与文本快照
- `watch_status.json`：进程、CPU、任务、Hessian 与环境状态的机器可读快照
- `logs/`：逐任务日志
- `tasks/`：逐任务 Stage 8 输出与模型检查点
- `phase_a_results.json`：合并结果
- `phase_a_summary.md`：门控摘要

## 实时监控与掉线恢复

- 网页：`2_Data/Real_Data/New_Design/_pipeline/stage8_phase_a/status.html`（每 15 s 自动刷新）。
- 作业面板 id：`stage8_phase_a`；标题为“Stage 8 Phase A（29 人 fit-only）”。
- Task Scheduler：`DSH_stage8_phase_a_watch`；独立进程每 30 s 采样一次主控、Python worker、累计 CPU 与周期 CPU 增量。
- 存活判断：主控 PID 与其 Python 子进程必须真实存在；**不把日志 mtime 当静默判死依据**，因为当前 worker 只在模型开始/结束时写日志。
- 完成判断：优先读逐任务 `stage8_group_*.json`；页面不会把 Hessian 完成写成 ELPD 完成。
- 自动恢复：主控消失且批次未完成时，按 300 s 冷却、最多 5 次调用 `_stage8_phase_a_launch.cmd`；launcher 固定带 `--resume`，并在启动前检查主控 PID。
- 单例保护：`stage8_phase_a.py` 使用 OS 文件锁；重复启动会被拒绝，进程死亡后锁自动释放，不会因残留锁文件永久阻塞。

固定入口：

```powershell
D:\Conda\python.exe -X utf8 1_Code\Experiment\stage8_phase_a_watch.py --once
```

人工掉线后可执行：

```powershell
1_Code\Experiment\_stage8_phase_a_launch.cmd
```

## 结果审核（2026-11-30 完成）

- 8/8 任务均以 `returncode=0` 完成，墙钟约 2 h 20 min；29 人、8/6/8/7，无输入拒绝。
- checkpoint、逐任务 group JSON 与 `phase_a_results.json` 的 `fit/hyper/seconds` 核心字段一致；全部 `loo=None`，无 PPC。
- 8 个拟合均在 `n_em=12` 达上限，最后 EM step 为 0.0151–0.0540，均未达到 `1e-4`。
- 官方含先验 Hessian：仅 G2 M-T1 非正定；去掉先验后：M-T1 四组全部非正定，M-T3 仅 G2 非正定。
- M-T1 的 `ρ` 贴近上界 3：四组点估计 2.75–2.84，被试众数 27/29 >2.65。正式结论应报识别性失败并停止 M-T1 LOO。
- M-T3 暂只算门控初过，G2 依赖先验曲率；因 EM 未收敛，不能把参数或 Hessian 作为最终定量结果。
- 完整审核与复现命令见 `4_Reports/Stage8_PhaseA_结果审核_20261130.md`。

## 决策门

1. M-T3 Hessian 正定：作为主参数结果，后续单独运行 M-T3 PPC/必要的 LOO。
2. M-T1 Hessian 非正定：停止该组 M-T1 LOO，正式写“本设计下不可识别”。
3. M-T1 四组均正定：才进入 trial-level LOO，先 `n_draws=25`，稳定后再考虑 50。

## 代码改动边界

- `stage8_run.py`：模型子集、fit-only、analytic 默认、PPC 抽样语义、P 组内中性化、批处理保护非零退出、成本预估校准。
- `run_pipeline.py`：显式 `--allow-large` 透传；formal 启用 P 组内中性化。
- `stage8_phase_a.py`：29 人筛选与 8 worker 并行编排。
- `stage8_phase_a_watch.py`：Phase A 专用看板、进程/CPU 健康检查、作业面板心跳与自动 resume。
- `_stage8_phase_a_launch.cmd` / `_stage8_phase_a_watch.cmd`：CRLF 启动入口；分别负责 resume 与计划任务监控。
- `check_stage8_phase_a_watch.py`：看板状态推导、Hessian 读取、CPU 增量、ETA、fit-only 边界与落盘测试。
- 未修改似然、模型参数边界、CRLB、LOO 健康判据或一手数据。

## 2026-12-02 后续

- Phase A 分钟级监控计划任务已完成使命，已于 2026-12-02 停用；它此前每 1 分钟启动一次交互式 `cmd.exe`，是黑色 cmd 闪窗的来源。
- M-T3 热启动续算使用 `stage8_phase_a_continue_mt3.py`，隐藏计划任务 `DSH_stage8_mt3_continue` 直接由 `pythonw.exe` 启动，不再经过可见 `cmd.exe`。
- 续算运行记录：`Stage8_MT3_热启动续算_运行记录_20261202.md`。
