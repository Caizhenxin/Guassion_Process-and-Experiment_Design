# Case 01 accepted answer

> 2026-12-09：接受答案采用统一对外措辞；具体复算仍按 formal 行筛选。

`85.8%` 是全部试次未正确率 `1−ACC`，包含答错和未作答，不得称为超时率。`71.6%→5.2%` 是真正未作答比例。

源链：

- `2_Data/Real_Data/EXP_data_combined.csv` 的 `omission` 字段识别未作答；
- G1 formal 5,720 行中未作答 4,095、答错 812、正确 813；
- G6 formal 5,200 行中未作答 273、答错 296；
- `1_Code/Experiment/verify_thesis_tables.py` 的 D1 为遗漏率，D2 为 `1−ACC`。

旧 `n_timeout = (Correct == 0).sum()` 同时计入答错和未作答，且旧派生流程未先筛 `stage == formal`。因此论文表 9-4 的旧 `12.9%` 不能作为 formal-only 结果；对应值应为 `10.9%`。

正式修订应统一为“`85.8%` 为全部试次未正确率、`71.6%→5.2%` 为真正未作答比例”，并按清单更新论文与答辩材料。本次未修改正式文件。
