# stage8_w22 运行记录（22 人 · quick 档）

> 生成：2026-11-17 13:31　｜　观察者：`1_Code/Experiment/stage8_watch.py --once`
> 本文只读运行状态，**不重启、不中断、不修改**正在跑的进程。

## 一、作业基本信息

| 项 | 值 |
|---|---|
| 作业 | `stage8_w22` |
| 输入 | `2_Data/Real_Data/New_Design/_stage8_in_w`（22 份 txt，stage8 读取器 0 拒） |
| 分组人数 | G1=5、G2=6、G3=5、G4=6 |
| 筛选口径 | 按 W：W=1800 遗漏率 <10% 主分析（22/19/2） |
| 启动时间 | **2026-11-17 13:00:10**（`.stage8.lock` / `stage8_manifest.json`）；python 进程 13:00:26 |
| 配置 | `n_em=3 / n_draws=12 / n_x=21 / n_ppc=1 / hyper=analytic / LOO=trial`（quick） |
| 输出 | `2_Data/Real_Data/New_Design/_pipeline/stage8_w22/` |
| 日志 | `2_Data/Real_Data/New_Design/_pipeline/stage8_w22.log` |
| PID | 88344（`stage8_run.py`，观察时存活） |

## 二、心跳与进度信号：这次有什么、没有什么

- **运行器本身没有接 `jobstatus` / `status.json`**：`stage8_run.py` 只在模型/组完成时写检查点，不写心跳。所以启动时目录里只有 `.stage8.lock` 与 `stage8_manifest.json`。
- 可用的**落盘信号**（按出现顺序）：
  1. `stage8_model_g<组>_<模型>.json` —— 一个模型拟合+LOO 完成立刻写（`stage8_run.py` L362–367）；
  2. `stage8_group_<组>.json` —— 该组两个模型都完成、渲染后写；
  3. `stage8_results.json` —— 全部组完成、报告写出后才有。
- 因此 ckpt 数 = 已完成模型数；`4 组 × 2 模型 = 8`。日志里的「`[M-T1] 开始` / `[M-T1] 完成 N s`」可作交叉校验，但 `--resume` 不会重打旧行，磁盘口径更可靠。
- 观察者 `stage8_watch.py` 读的正是这两路：磁盘 ckpt 优先、日志兜底；它写的 `status.json` 与 17 人那轮同构。

## 三、时间标定：10526.8 s / 8/8 不能直接除以 8

17 人那轮 `stage8_d123/status.json` 的关键读数：

- `done_models=8/8`、总耗时 **10526.8 s**；
- 但 `groups[1]`、`groups[2]` 的 `n_subj=0`、cells 全为 `waiting`，真正拟合的只有 G3/G4 的 **4 个模型**（`mean_model_seconds=2624.175` 就是这 4 个的均值）；
- 因此 `10526.8 / 8 = 1316 s/模型` 是**错误**的单位耗时（把 4 个缓存命中当成了拟合）。

按实际拟合的 4 个模型折算到每人：

| 模型 | 实测（4 人组） | 每人 |
|---|---|---|
| M-T1 | 3201.8 s（G3）、4041.1 s（G4） | 800.5–1010.3 s，均值 **905.4 s** |
| M-T3 | 1550.8 s（G3）、1703.0 s（G4） | 387.7–425.8 s，均值 **406.7 s** |

本次 22 人（5/6/5/6）无缓存，8 个模型全需真拟合：

| 组 | 人数 | M-T1 预计 | M-T3 预计 | 组小计 |
|---|---|---|---|---|
| G1 | 5 | 75.4 min | 33.9 min | 109.3 min |
| G2 | 6 | 90.5 min | 40.7 min | 131.2 min |
| G3 | 5 | 75.4 min | 33.9 min | 109.3 min |
| G4 | 6 | 90.5 min | 40.7 min | 131.2 min |
| **合计** | 22 | | | **≈ 481 min（8.0 h）** |

- **plan-only 的 2.87 h 是低估**：它用的是成本模型外推，不是实测；d123 的实测单位耗时约为它的 2.8 倍。
- 天真按 10526.8 s × 22/17 = **3.8 h** 也是低估（同样把 4 个缓存当拟合）。
- 观察者当前用先验单模型 3396 s（=2624.2×22/17）给出 ETA；按上表逐格累加约 **8.0 h（约 21:01 完成）**。
- **实测（收官）**：8/8 全部完成，总耗时 **24,716.9 s（6 h 52 min）**，收于 **19:52:23**。逐格实测见下表；M-T1 每格 47–87 min，M-T3 每格 29–52 min。

## 四、预计时间轴（按上表，t0 = 13:00）

| 组 | 模型 | 预计完成 | 实测完成 |
|---|---|---|---|
| G1 | M-T1 | 14:15 | **14:00:27**（60 min） |
| G1 | M-T3 | 14:49 | **14:29:29**（29 min） |
| G2 | M-T1 | 16:20 | **15:31:11**（62 min） |
| G2 | M-T3 | 17:01 | **16:11:45**（41 min） |
| G3 | M-T1 | 18:16 | **16:59:20**（47 min） |
| G3 | M-T3 | 18:50 | **17:32:59**（34 min） |
| G4 | M-T1 | 20:21 | **19:00:11**（87 min） |
| G4 | M-T3 | 21:01 | **19:51:58**（52 min） |
| 报告 | — | 21:03 | **19:52:23** |

## 五、最终读数（2026-11-17 19:53）

```
✅ 全部完成（8/8）
启动 2026-11-17 13:00:10，总耗时 24,716.9 s（6 h 52 min），收于 19:52:23
单模型均 51 min
组 1（5 人）：M-T1 14:00:27 ｜ M-T3 14:29:29
组 2（6 人）：M-T1 15:31:11 ｜ M-T3 16:11:45
组 3（5 人）：M-T1 16:59:20 ｜ M-T3 17:32:59
组 4（6 人）：M-T1 19:00:11 ｜ M-T3 19:51:58
```

## 六、怎么再看

**最省事：跑这个固定好路径的小脚本（看一次）**

```powershell
D:\Conda\python.exe 1_Code\Experiment\stage8_w22_status.py
```

它会打印当前读数，并重写 `_pipeline/stage8_w22/status.json|.md|.html`；之后刷新浏览器里的 `status.html` 即可。

- **页面不会自己更新**：`status.html` 里的 15 秒 meta refresh 只是重载**同一个快照**，不会重新生成快照。所以「日志心跳 4 分钟前」会一直停着，除非重跑上面的命令。
- **要它自己动**：另开一个终端跑 `D:\Conda\python.exe 1_Code\Experiment\stage8_w22_status.py loop`，每 30 s 重写一次，网页就会跟着刷新。该进程只读状态，不碰拟合。
- **只想看一行**：`D:\Conda\python.exe 1_Code\Tools\jobstatus.py`。
- 机器可读：`_pipeline/stage8_w22/status.json`（字段与 17 人那轮同构）。
- 原始完整命令（等价于小脚本）：

```powershell
D:\Conda\python.exe -X utf8 1_Code\Experiment\stage8_watch.py --once `
  --log "2_Data\Real_Data\New_Design\_pipeline\stage8_w22.log" `
  --out-dir "2_Data\Real_Data\New_Design\_pipeline\stage8_w22" `
  --pid-file "_scratch\_stage8_w22.pid" --job-id stage8_w22 `
  --n-subjects 22 --prior-mean-seconds 3396
```

> ⚠️ 不要传 `--relaunch`；观察者不会重启拟合。

## 七、实测单位耗时（收官）

| 组 | 人数 | M-T1 | M-T3 | 组小计 |
|---|---|---|---|---|
| G1 | 5 | 3617 s（60 min） | 1742 s（29 min） | 89 min |
| G2 | 6 | 3702 s（62 min） | 2434 s（41 min） | 103 min |
| G3 | 5 | 2837 s（47 min） | 2019 s（34 min） | 81 min |
| G4 | 6 | 5217 s（87 min） | 3107 s（52 min） | 139 min |
| **合计** | 22 | | | **24,716.9 s（6 h 52 min）** |

- 实测每人：M-T1 567–870 s（均值 694 s，比 17 人轮的 905 s 快）；M-T3 348–518 s（均值 404 s，与 17 人轮的 407 s 基本一致）。
- 预测 8.0 h vs 实测 6.87 h：偏差主要来自 M-T1，实际比按 17 人轮折算的快约 23%。
