# Agent Workflow

> 日期：2026-12-07  
> 最近更新：2026-12-09
> 状态：8 步工作系统搭建完成；两个仅草稿自动化已启用
> 参考：https://x.com/Hugh96Mh/status/2129041710378557728

## 定位

这里是本项目用于试验 Agent 工作系统的独立目录。它承载可迁移的纯文本记忆、Skills、Evals 与 Briefs，不替代项目现有的根 `AGENTS.md`、`_交接/`、`5_Reference/` 或总台待办板。

## 主交付

- [完整搭建与使用指南](docs/完整搭建与使用指南.md)：系统定位、八步搭建过程、日常使用、边界与当前成熟度。
- [组会技术分享 HTML](presentation/组会技术分享.html)：单文件 17 页演示稿，支持方向键翻页、`N` 查看讲者备注、`F` 全屏，以及浏览器打印为 PDF。

建议先读使用指南，再用浏览器直接打开 HTML 演示稿。

## 目录

```text
Agent_Workflow/
├─ brain/
│  ├─ AGENTS.md       # 记忆库入口规则（第 2 步写入）
│  ├─ me.md           # 关于机主的事实与决策方式
│  ├─ voice.md        # 表达风格、正反样例
│  ├─ facts.md        # 已核实、允许使用的事实
│  ├─ decisions.md    # 时间、决定、理由与影响
│  ├─ taste.md        # 喜欢/厌恶的作品及质量标准
│  ├─ inbox.md        # 未分拣的零散想法
│  ├─ people/         # 一人一页
│  ├─ projects/       # 一项目一页
│  ├─ skills/         # 一技能一目录，入口为 SKILL.md
│  ├─ evals/          # 一技能一套案例、评分标准与结果
│  └─ briefs/         # 结构化任务说明
├─ docs/              # 使用与复现说明
└─ presentation/      # 组会技术分享
```

## 八步进度

- [x] 1. 创建 `brain/` 目录骨架
- [x] 2. 写入 `brain/AGENTS.md` 铁律
- [x] 3. 采访并填写 `me.md`、`voice.md`、`facts.md`（充分后于 18/25 问收口）
- [x] 4. 选一项每周最讨厌的工作，实做并沉淀为 Skill
- [x] 5. 收集 10 个真实案例并建立 Eval
- [x] 6. 运行 Eval 并汇报通过率（同模型 smoke：10/10 案例、51/51 题项）
- [x] 7. 采访喜恶作品并填写 `taste.md`
- [x] 8. 配置草稿晨报与每晚复盘自动化

## 运行边界

- 第 1–2 步建立结构与规则；第 3 步在用户确认后写入事实、偏好和表达样本。
- 后续新增真实事实必须标日期；未知信息留空并向机主提问。
- 在正式接入项目根入口之前，本目录只是独立试验系统，不会被自动当作项目总规则读取。

## 自动化

- 工作日晨间简报：`07:30`，仅写 `brain/briefs/morning/YYYY-MM-DD.md`。
- 每晚复盘：`23:00`，仅写 `brain/proposed/YYYY-MM-DD.md`。
- 系统状态和 Automation ID 见 `brain/automations.md`。
