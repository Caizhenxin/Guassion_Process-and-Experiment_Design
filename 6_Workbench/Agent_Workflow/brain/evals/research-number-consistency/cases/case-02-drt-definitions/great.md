# Case 02 accepted answer

ΔRT 不能脱离口径比较。当前审计至少区分：

- `D4`：正确且已响应试次，不限 RT 窗，合并均值；
- `D5`：正确且已响应，限制 `150 ≤ RT ≤ T+W`，合并均值；
- `D5′`：同一窗口，但先计算被试 ΔRT，再取组均值；
- `D7`：只取匹配试次，窗口内计算。

统一符号为 `ΔRT = 他人 − 自我`，正值表示自我更快；`ΔACC = 自我 − 他人`，正值表示自我更准。任何表格都要同时标注 G/D 标签、试次类型、窗口和汇总层级。

可复现入口是 `1_Code/Experiment/verify_thesis_tables.py` 的 D1–D7 定义与 `2_Data/Real_Data/EXP_data_combined.csv`。本次只核对口径，不修改论文数值。
