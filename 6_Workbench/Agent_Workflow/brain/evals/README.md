# Evals

每套 Eval 与对应 Skill 同名。建议使用以下结构：

```text
evals/<skill-name>/
├─ cases/<case-id>/
│  ├─ input.md
│  ├─ great.md
│  └─ notes.md
├─ grader.md
└─ results/YYYY-MM-DD.md
```

评分只使用“通过 / 不通过”；调优期间不得修改案例与评分标准。

## 现有 Eval

- `research-number-consistency/`：10 个真实开发种子案例，其中 6 个高难度；尚未达到 D-004 要求的正式晋级规模。
