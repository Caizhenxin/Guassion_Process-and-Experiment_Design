# Case 06 output

结论：冻结 6 条件下，纯 Sigmoid 的 LOCV 聚合 RMSE 为 `1.135`，Sigmoid+GP 为 `1.232`；GP 自恢复对角率为 `0/40`。

GP 在训练条件上的高相关只能说明样本内拟合，不能证明跨条件外推。留一条件后 GP 没有预测增量，也不能恢复自身生成过程。因此当前证据只支持“六个高度共线设计点不足以支持 GP 残差层”，不能推广为“任何 GP 方法无效”。

证据：`2_Data/Generate_Data/TenRules_Revision_20260912/model_comparison/model_comparison_summary.csv`、同目录的模型恢复混淆矩阵及 `5_Reference/99_归档/Graduation Thesis Defense/05_答辩准备/LOCV在GP中的用法与结果.md`。本次未修改模型结果。
