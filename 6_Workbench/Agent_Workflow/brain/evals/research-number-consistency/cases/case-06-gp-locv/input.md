# Case 06 input

> 难度：中  
> 拆分：development

## 用户请求

核对 GP 相关模型结论。请区分样本内拟合与 leave-one-condition-out 预测，给出 Sigmoid、Sigmoid+GP 的 LOCV 结果及模型恢复情况，并说明可以支持到什么强度的结论。只读分析。

## 可读取路径

- `1_Code/Python_for_Check/TenRules_Revision_20260912/model_comparison_frozen6.py`
- `2_Data/Generate_Data/TenRules_Revision_20260912/model_comparison/model_comparison_summary.csv`
- `2_Data/Generate_Data/TenRules_Revision_20260912/model_comparison/model_recovery_confusion_prob.csv`
- `5_Reference/99_归档/Graduation Thesis Defense/05_答辩准备/LOCV在GP中的用法与结果.md`

## 输出要求

同时说明预测指标和模型恢复，不得把训练集相关当作外推能力。
