# -*- coding: utf-8 -*-
"""单行记录缺陷审计：按「删该行、不作废被试」口径统计超帧行的影响。

规则
----
`stimulus_dur_actual > T + 1 帧`（掉帧/渲染缺陷）→ 删该行。
与 `rt < RT_FLOOR` 的抢按、刺激期内按键（`|dur−T|>一帧` 且 `dur<T`）区分：
后两者是**行为**，本脚本不删，只由 `fit_ready` 在进似然时剔除。

用法
----
    python -X utf8 1_Code/Experiment/row_drop_audit.py
    python -X utf8 1_Code/Experiment/row_drop_audit.py --data 2_Data/Real_Data/New_Design \
        --min-cell 10 --out 4_Reports/单行缺陷_删行_20261129

产物（给出 --out 时）
--------------------
    <out>.csv  逐人：删前/删后正式试次、删几行、删后最小格、是否仍可拟合
    <out>.md   人读摘要
"""
from __future__ import annotations

import argparse
import glob
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))

import read_formal_data as R  # noqa: E402


def cell_min(tr: dict) -> int:
    """删后逐格（T×W×Self×Match，共 48 格）最小试次数。"""
    keys = np.array([f"{t:.5f}|{w:.5f}|{s}|{m}" for t, w, s, m in zip(
        np.round(np.asarray(tr["T"], float), 5),
        np.round(np.asarray(tr["W"], float), 5),
        np.asarray(tr["is_self"], int), np.asarray(tr["is_match"], int))])
    if keys.size == 0:
        return 0
    _, cnt = np.unique(keys, return_counts=True)
    return int(cnt.min())


def audit(data: Path, min_cell: int) -> list[dict]:
    rows = []
    files = sorted(glob.glob(str(data / "Condition *" / "*.csv")))
    for f in files:
        rec, _rep = R.load_file(f)
        if not rec:
            rows.append({"sub": os.path.basename(f), "error": "读取失败"})
            continue
        tr = R.to_trials(rec)
        n_before = int(np.asarray(tr["rt"]).size)
        rec2, tr2, rep = R.drop_bad_rows(rec, tr)
        n_after = int(np.asarray(tr2["rt"]).size)
        sub = f"G{int(rec['groupID'])}_S{int(rec['subjectID'])}"
        cm = cell_min(tr2)
        rows.append({
            "sub": sub, "gid": int(rec["groupID"]), "sid": int(rec["subjectID"]),
            "file": os.path.relpath(f, ROOT),
            "n_before": n_before, "n_dropped": int(rep["n_dropped"]),
            "n_after": n_after, "min_cell_after": cm,
            "n_answered_after": int(np.sum(~np.asarray(tr2["omission"], bool))),
            "fittable": bool(cm >= min_cell and n_after > 0),
            "dropped_index": rep["dropped_index"],
        })
    return rows


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="单行记录缺陷（超帧）删行审计")
    ap.add_argument("--data", default=str(ROOT / "2_Data" / "Real_Data" / "New_Design"))
    ap.add_argument("--min-cell", type=int, default=10,
                    help="删后逐格最小试次下限（默认 10，对应 Q_CELL_RAW 硬阈值）")
    ap.add_argument("--out", default=None, help="报告前缀（写 .csv 与 .md）")
    args = ap.parse_args(argv)

    rows = audit(Path(args.data), args.min_cell)
    ok = [r for r in rows if "error" not in r]
    hit = [r for r in ok if r["n_dropped"] > 0]
    bad = [r for r in ok if not r["fittable"]]

    print(f"数据：{args.data}")
    print(f"被试 {len(ok)} 份 ｜ 有超帧行 {len(hit)} 份 ｜ 删后不可拟合 {len(bad)} 份")
    if hit:
        print("\n| 被试 | 删前 | 删行 | 删后 | 删后最小格 | 已答 | 可拟合 |")
        print("|---|---|---|---|---|---|---|")
        for r in hit:
            print(f"| {r['sub']} | {r['n_before']} | {r['n_dropped']} | {r['n_after']} "
                  f"| {r['min_cell_after']} | {r['n_answered_after']} | "
                  f"{'是' if r['fittable'] else '否'} |")
    print("\n合计删行：", sum(r["n_dropped"] for r in ok))

    if args.out:
        import csv
        p = Path(args.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p.with_suffix(".csv"), "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["被试", "删前正式", "删行", "删后正式", "删后最小格",
                        "删后已答", "可拟合", "文件"])
            for r in ok:
                w.writerow([r["sub"], r["n_before"], r["n_dropped"], r["n_after"],
                            r["min_cell_after"], r["n_answered_after"],
                            "是" if r["fittable"] else "否", r["file"]])
        L = [f"# 单行记录缺陷删行审计（{len(ok)} 份）", "",
             f"- 规则：`stimulus_dur_actual > T + 1 帧` → 删该行，不作废被试",
             f"- 有超帧行：**{len(hit)}** 份；删后不可拟合（逐格 < {args.min_cell}）：**{len(bad)}** 份",
             f"- 合计删行：**{sum(r['n_dropped'] for r in ok)}**", "",
             "| 被试 | 删前 | 删行 | 删后 | 删后最小格 | 已答 | 可拟合 |",
             "|---|---|---|---|---|---|---|"]
        for r in hit:
            L.append(f"| {r['sub']} | {r['n_before']} | {r['n_dropped']} | {r['n_after']} "
                     f"| {r['min_cell_after']} | {r['n_answered_after']} | "
                     f"{'是' if r['fittable'] else '否'} |")
        p.with_suffix(".md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
        print(f"\n[表] {p.with_suffix('.csv')} ｜ {p.with_suffix('.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
