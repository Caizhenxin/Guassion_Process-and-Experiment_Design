# -*- coding: utf-8 -*-
"""
v5.1 交付件生成器（2026-11-03）
===============================
复用 v5 的排版内核（`_build_docx_v5.py`），只换源文件与输出路径：
  源：`_v51_正文.md`（由 `_v51_part1..3.md` 顺序拼接）
  出：`5_Reference/05_交付件/毕业论文_蔡振辛_初稿v5.1_图版_20261103.docx`

用法：python -X utf8 _build_docx_v51.py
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

B.SRC = BASE / "_v51_正文.md"
B.OUT = B.ROOT / "5_Reference" / "05_交付件" / "毕业论文_蔡振辛_初稿v5.1_图版_20261103.docx"
B.build()
