# -*- coding: utf-8 -*-
"""v5.5 交付件生成器（2026-12-12）。

基于 v5.4 排版内核生成：主结果保持 29 人；修正摘要旧分辨率表述；
图 9-2 改为 29 人主分析版本，图 8-2 使用动态 29 人统计量。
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

B.SRC = BASE / "_v55_正文.md"
B.OUT = (
    B.ROOT
    / "5_Reference"
    / "05_交付件"
    / "毕业论文_蔡振辛_初稿v5.5_图版_20261212.docx"
)

# v5.5 的 29 人实测对照图，替换 v5.3 遗留的 17 人图。
B.FIG_FILES["old_vs_new"] = (
    B.RC,
    "fig_spe_old_vs_new_v54.png",
)

B.build()
