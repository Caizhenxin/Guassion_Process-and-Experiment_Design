# Case 10 output

结论：

- 旧程序绝对截止时刻为 `onset+T+W`；
- 当前正式程序为 `onset+W`；
- 语义换算为 `W_current=T+W_legacy`；
- 旧程序反应窗口在 `T+200 ms` 才打开，而当前程序从 onset 起采集；项目记录以 `T+200 ms` 概括完整时序偏移。

证据：`1_Code/AutoRA_SPE/spe_design_model.py`、`1_Code/AutoRA_SPE/spe_timing_convention.py`、`1_Code/Experiment/exp_matlab/Exp_Design_Formal.m` 与 `5_Reference/99_归档/Graduation Thesis Defense/02_代码/代码架构与核心实现索引.md`。

跨代比较必须经过换算，不能把同名 W 当作同一截止时间。本次未修改代码。
