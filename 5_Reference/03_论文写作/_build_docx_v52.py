# -*- coding: utf-8 -*-
"""
v5.2 交付件生成器（2026-11-29）
===============================
复用 v5 排版内核，只换源文件与输出路径：
  源：`_v52_正文.md`（v5.1 顺延 + 新第 4 章 + N_main=29 回填）
  出：`5_Reference/05_交付件/毕业论文_蔡振辛_初稿v5.2_图版_20261129.docx`

用法：python -X utf8 _build_docx_v52.py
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

B.SRC = BASE / "_v52_正文.md"
B.OUT = B.ROOT / "5_Reference" / "05_交付件" / "毕业论文_蔡振辛_初稿v5.2_图版_20261129.docx"
B.build()
