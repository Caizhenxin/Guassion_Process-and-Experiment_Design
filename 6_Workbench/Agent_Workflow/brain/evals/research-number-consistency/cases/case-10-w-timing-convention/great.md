# Case 10 accepted answer

- 旧程序绝对截止时刻：`onset + T + W`；
- 当前正式程序绝对截止时刻：`onset + W`；
- 两代 W 的语义换算为 `W_current = T + W_legacy`；旧程序反应窗口还在 `T + 200 ms` 才打开，而当前程序从 onset 起采集。
- 项目记录以 `T + 200 ms` 概括两代完整时序偏移；引用时必须同时说明上述公式与窗口开放时刻，不能只比较同名 W。

跨代比较前必须调用 `1_Code/AutoRA_SPE/spe_timing_convention.py` 或按同一公式换算，不能把两代相同数值的 W 当作同一截止时间。
