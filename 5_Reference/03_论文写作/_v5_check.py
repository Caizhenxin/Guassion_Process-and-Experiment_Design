# -*- coding: utf-8 -*-
"""v5 正文一致性自检：图表编号、正文引用、参考文献是否被引用、篇幅统计"""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else BASE / "_v5_正文.md"
text = SRC.read_text(encoding="utf-8-sig")
# 与生成器一致：先统一图/表编号与数字之间的空格
text = re.sub(r"图\s+(\d+-\d+)", r"图\1", text)
text = re.sub(r"表\s+([A-D]?\d+-\d+)", r"表\1", text)
lines = text.splitlines()

ref_i = next(i for i, l in enumerate(lines) if l.strip() == "# 参考文献")
apx_i = next(i for i, l in enumerate(lines) if l.strip().startswith("# 附录A"))
body = "\n".join(lines[:ref_i])
refs = [l.strip() for l in lines[ref_i + 1:apx_i] if l.strip() and not l.strip().startswith("#")]

# 图题：以 **图 开头的加粗行
fig_caps = []
for l in lines:
    s = l.strip()
    if s.startswith("**图"):
        m = re.match(r"\*\*(图[A-D]?\d+-\d+)", s)
        if m:
            fig_caps.append(m.group(1))

# 表题：以“表X-Y”开头，且下一个非空行是表格
tab_caps = []
for i, l in enumerate(lines):
    s = l.strip()
    m = re.match(r"(表[A-D]?\d+-\d+)", s)
    if not m:
        continue
    j = i + 1
    while j < len(lines) and not lines[j].strip():
        j += 1
    if j < len(lines) and lines[j].strip().startswith("|"):
        tab_caps.append(m.group(1))

print(f"图题 {len(fig_caps)}：{fig_caps}")
print(f"表题 {len(tab_caps)}：{tab_caps}")

print("\n【图：正文引用（图题之外的出现次数）】")
bad = []
for fid in fig_caps:
    n = len(re.findall(fid, body)) - 1
    if n < 1:
        bad.append(fid)
    print(f"  {fid}: {n}")
print("\n【表：正文引用（表题之外的出现次数）】")
for tid in tab_caps:
    n = len(re.findall(tid, body)) - 1
    if n < 1:
        bad.append(tid)
    print(f"  {tid}: {n}")

print(f"\n⚠️ 未被正文引用的图表：{bad}")

print(f"\n参考文献 {len(refs)} 条；未被正文引用者：")
miss = []
for r in refs:
    if re.match(r"[\u4e00-\u9fa5]", r):
        key = re.split(r"[,.]", r)[0].strip()
    elif r.startswith("Open Science Collaboration"):
        key = "Open Science Collaboration"
    else:
        key = re.split(r"[,.(]", r)[0].strip()
    if key not in body:
        miss.append((key, r[:55]))
for k, r in miss:
    print(f"  ⚠️ {k} :: {r}")
if not miss:
    print("  （无）")

chs = [l for l in lines if l.startswith("# 第")]
print(f"\n章 {len(chs)} 个；正文（不含参考文献与附录）字符数：{len(body)}")
