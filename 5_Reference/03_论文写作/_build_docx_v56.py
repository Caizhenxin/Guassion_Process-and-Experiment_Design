# -*- coding: utf-8 -*-
"""v5.6 交付件生成器（2026-12-12）。

基于 v5.5 排版内核生成：全部实质性实证结果统一为 29 人主分析；
删除 17 人阶段样本正文敏感性节与附录交叉引用。
"""
from __future__ import annotations

import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import _build_docx_v5 as B  # noqa: E402

B.SRC = BASE / "_v56_正文.md"
B.OUT = (
    B.ROOT
    / "5_Reference"
    / "05_交付件"
    / "毕业论文_蔡振辛_初稿v5.6_图版_20261212.docx"
)

# 29 人实测对照图。
B.FIG_FILES["old_vs_new"] = (
    B.RC,
    "fig_spe_old_vs_new_v54.png",
)

B.build()
