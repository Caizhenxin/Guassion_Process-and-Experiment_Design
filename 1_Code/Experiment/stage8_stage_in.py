"""按遗漏率把 New_Design 的场次分成「主分析 / 敏感性 / 剔除」，并把选中场次
硬链接成扁平目录喂给 `stage8_run.py`。

为什么要按 W 分组判定
--------------------
本设计的反应期限 W ∈ {800, 1200, 1800} ms。W 越短，RT 分布被右截断得越早，
超时率就越高——这是**设计**的性质，不是**被试**的投入度。统一阈值把
「窗口太短」误记成「人不认真」：43 人里按整体遗漏率 <10% 只剩 6 人，
低于层级模型要求的 `MIN_N_HIER=10`。

规则表（唯一落点，改口径只改这里）
--------------------------------
`TIERS`：三段阈值；`REF_RULES`：拿哪个统计量去和阈值比。

* ``uniform``：全部正式试次的遗漏率。**旧规则**，保留用于敏感性对比。
* ``w1800``  ：只用 W=1800 块（期限最宽松、截断最轻的**事前指定**参照窗）。
* ``min``    ：该被试三个 W 块里遗漏率最低的一块（被试内最优窗作基准）。

用法
----
    # 旧规则（可复现，用于敏感性对比）
    python -X utf8 1_Code/Experiment/stage8_stage_in.py --rule uniform

    # 新规则：主分析 22 人，写表并生成 stage8 输入目录
    python -X utf8 1_Code/Experiment/stage8_stage_in.py --rule w1800 \
        --tier main --link-dir 2_Data/Real_Data/New_Design/_stage8_in_w \
        --out 4_Reports/筛查_New_Design_按W_20261117
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))

import real_data_check as R                                      # noqa: E402

DATA_DEFAULT = ROOT / "2_Data" / "Real_Data" / "New_Design"

#: 三段阈值（上界，不含）：<0.10 主分析；[0.10, 0.35] 敏感性；>0.35 剔除。
TIERS = ((0.10, "main"), (0.35, "sensitivity"), (float("inf"), "exclude"))

#: 参照统计量。键同时是命令行取值。
REF_RULES = {
    "uniform": "全部正式试次的遗漏率（旧规则）",
    "w1800": "W=1800 块的遗漏率（事前指定参照窗）",
    "min": "该被试三个 W 块中遗漏率最低的一块（被试内最优窗）",
}

TIER_CN = {"main": "主分析", "sensitivity": "敏感性", "exclude": "剔除"}
CAND_RE = re.compile(r"^EXP_data_group(\d+)_(\d+)\.csv$", re.I)
TXT_RE = re.compile(r"^exp_group(\d+)_subject(\d+)\.txt$", re.I)


def tier_of(x: float) -> str:
    for cut, name in TIERS:
        if x < cut:
            return name
    return "exclude"


def load_subject_omission(data: Path) -> pd.DataFrame:
    """逐被试、逐 W 块的遗漏率（只算正式试次；遗漏 = 未在期限内响应）。"""
    rows = []
    for cond in sorted(data.glob("Condition *")):
        for f in sorted(cond.glob("*.csv")):
            m = CAND_RE.match(f.name)
            if not m:
                continue
            gid, sid = int(m.group(1)), int(m.group(2))
            df = R.load_files([f])
            formal = df[df["is_formal"]]
            if not len(formal):
                continue
            rec = {
                "group": gid, "subject": sid, "subject_id": f"{gid}-{sid}",
                "n_formal": int(len(formal)),
                "omit_overall": float(1.0 - formal["responded"].mean()),
            }
            for w, sub in formal.groupby("W_lvl"):
                rec[f"omit_w{int(w)}"] = float(1.0 - sub["responded"].mean())
                rec[f"n_w{int(w)}"] = int(len(sub))
            rows.append(rec)
    if not rows:
        raise SystemExit(f"没找到 CSV：{data}")
    out = pd.DataFrame(rows).sort_values(["group", "subject"]).reset_index(drop=True)
    for w in (800, 1200, 1800):
        if f"omit_w{w}" not in out:
            out[f"omit_w{w}"] = float("nan")
    return out


def ref_value(row: "pd.Series", rule: str) -> float:
    if rule == "uniform":
        return float(row["omit_overall"])
    if rule == "w1800":
        return float(row["omit_w1800"])
    if rule == "min":
        vals = [row[f"omit_w{w}"] for w in (800, 1200, 1800)]
        return float(min(v for v in vals if v == v))
    raise ValueError(f"未知规则：{rule}（可选 {tuple(REF_RULES)}）")


def screen(data: Path, rule: str) -> pd.DataFrame:
    tab = load_subject_omission(data)
    tab["ref_omit"] = [ref_value(r, rule) for _, r in tab.iterrows()]
    tab["tier"] = [tier_of(x) for x in tab["ref_omit"]]
    tab["rule"] = rule
    return tab


def render(tab: pd.DataFrame, rule: str) -> str:
    cnt = tab["tier"].value_counts()
    n = {k: int(cnt.get(k, 0)) for k in TIER_CN}
    L = [f"# 被试筛选（规则 `{rule}`：{REF_RULES[rule]}）", "",
         f"- 场次：{len(tab)} ｜ 主分析 **{n['main']}** ｜ 敏感性 **{n['sensitivity']}** "
         f"｜ 剔除 **{n['exclude']}**",
         f"- 阈值表：<{TIERS[0][0]:.0%} 主分析；"
         f"[{TIERS[0][0]:.0%}, {TIERS[1][0]:.0%}] 敏感性；>{TIERS[1][0]:.0%} 剔除", "",
         "| 组-被试 | 整体遗漏 | W=800 | W=1200 | W=1800 | 参照值 | 判定 |",
         "|---|---|---|---|---|---|---|"]
    for _, r in tab.iterrows():
        L.append(f"| {r['subject_id']} | {r['omit_overall']:.1%} | "
                 f"{r['omit_w800']:.1%} | {r['omit_w1200']:.1%} | {r['omit_w1800']:.1%} | "
                 f"{r['ref_omit']:.1%} | {TIER_CN[r['tier']]} |")
    L.append("")
    for k in ("main", "sensitivity", "exclude"):
        ids = tab.loc[tab["tier"] == k, "subject_id"].tolist()
        L.append(f"- **{TIER_CN[k]}**（{len(ids)}）：{'、'.join(ids) if ids else '—'}")
    L.append("")
    return "\n".join(L)


def link_txt(tab: pd.DataFrame, tier: str, outdir: Path) -> int:
    want = {"main"} if tier == "main" else {"main", "sensitivity"}
    keep = {(int(r["group"]), int(r["subject"])) for _, r in tab.iterrows()
            if r["tier"] in want}
    outdir.mkdir(parents=True, exist_ok=True)
    for f in outdir.iterdir():
        if f.is_file():
            f.unlink()
    n = 0
    for src in sorted(outdir.parent.glob("Condition */*.txt")):
        m = TXT_RE.match(src.name)
        if not m or (int(m.group(1)), int(m.group(2))) not in keep:
            continue
        dst = outdir / src.name
        if dst.exists():
            dst.unlink()
        try:
            os.link(src, dst)
        except OSError:                       # 跨卷时退回复制；内容不变
            dst.write_bytes(src.read_bytes())
        n += 1
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="按遗漏率筛被试并生成 stage8 输入目录")
    ap.add_argument("--data", default=str(DATA_DEFAULT))
    ap.add_argument("--rule", choices=tuple(REF_RULES), default="w1800")
    ap.add_argument("--tier", choices=("main", "main+sens"), default="main",
                    help="主分析只用 main；主分析+敏感性对比用 main+sens")
    ap.add_argument("--link-dir", default=None,
                    help="把选中场次的 txt 硬链接到这个扁平目录（默认不生成）")
    ap.add_argument("--out", default=None, help="报告前缀（写 .md 与 .csv）")
    args = ap.parse_args(argv)

    data = Path(args.data).resolve()
    tab = screen(data, args.rule)
    rep = render(tab, args.rule)
    print(rep)

    if args.out:
        p = Path(args.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.with_suffix(".md").write_text(rep + "\n", encoding="utf-8", newline="\n")
        p.with_suffix(".csv").write_text(
            tab.to_csv(index=False), encoding="utf-8-sig", newline="\n")
        print(f"[表] {p.with_suffix('.md')} ｜ {p.with_suffix('.csv')}")

    if args.link_dir:
        outdir = Path(args.link_dir)
        if not outdir.is_absolute():
            outdir = ROOT / outdir
        n = link_txt(tab, args.tier, outdir)
        print(f"[输入] 硬链接 {n} 份 txt -> {outdir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
