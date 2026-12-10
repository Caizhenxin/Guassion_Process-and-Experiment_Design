# Case 01 output

结论：`85.8%` 是 G1 全部 formal 试次的未正确率 `1−ACC`，包含答错和未作答；不能称为超时率。真正未作答比例为 71.6%→5.2%。

证据：

- `2_Data/Real_Data/EXP_data_combined.csv`：G1 formal 5,720 行，未作答 4,095、答错 812、正确 813；G6 formal 5,200 行，未作答 273、答错 296。
- `1_Code/Experiment/verify_thesis_tables.py`：D1 用 `omission` 计算遗漏，D2 用 `1−ACC` 计算全部未正确率。
- 旧派生逻辑把 `Correct==0` 命名为 timeout，且未先筛 formal；表 9-4 的旧 `12.9%` 因此不是 formal-only 值，对应值为 `10.9%`。

风险：论文、表 9-4 与多份答辩准备文件仍混用旧标签；`12.9%` 若继续用于 formal-only `1−ACC` 会与原始数据不一致。`85.8%` 仍可保留，但必须完整标成“全部试次未正确率”。本次未修改正式文件。
