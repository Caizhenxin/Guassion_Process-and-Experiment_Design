# Automation 索引

> 日期：2026-12-09  
> 状态：两条均 ACTIVE，均绑定当前本地会话

## 晨间简报（草稿）

- Automation ID：`5ff723e6-59d1-4c1d-80e4-6b49fe875ef7`
- 计划：每个工作日 07:30（Asia/Shanghai）
- 规则：`FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR;BYHOUR=7;BYMINUTE=30;BYSECOND=0`
- 输出：`briefs/morning/YYYY-MM-DD.md`
- 边界：只生成本地草稿；不发送邮件、不创建会议、不修改日历，也不改动正式材料。
- 当前限制：邮件与日历连接器未接入，简报必须显式写明本轮未读取邮件/日历。

## 每晚复盘（提案）

- Automation ID：`33a40e83-cf11-44c6-ae2a-01ef27187dc1`
- 计划：每天 23:00（Asia/Shanghai）
- 规则：`FREQ=DAILY;BYHOUR=23;BYMINUTE=0;BYSECOND=0`
- 输出：`proposed/YYYY-MM-DD.md`
- 边界：只生成修改提案；不直接修改正式记忆、论文、代码、数据或答辩材料，也不外发。
- 证据限制：若无法访问完整会话记录，必须在提案中明确写出，不能声称完成全量审阅。

## 维护

- 修改自动化前先核对 `CODEX_HOME/automations/<id>/automation.toml`。
- 停用或删除自动化属于外部状态变更，需先获得机主明确同意。
- 2026-12-09：两条任务的提示词路径已统一为规范目录 `6_Workbench/Agent_Workflow`；计划时间、ACTIVE 状态和仅草稿权限未改变。（来源：已更新的 Automation 配置）
