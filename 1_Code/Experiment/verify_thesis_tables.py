"""核验论文表 3-1 / 表 4-1 / 表 8-4 的遗漏率与 ΔRT（C1–C4）。

为什么要单独一支脚本
====================
2026-11-07 的审计发现同一批 87/88 人数据在论文里出现了**三套数字**：

* 表 3-1 / 表 4-1：G1 遗漏 72.3%、G6 遗漏 6.7%；
* 摘要 / §4.3.1 / §10.1：W=300 遗漏 **85.8%**、W=1500 遗漏 **12.9%**；
* 表 8-4：同一批 G 的 ΔRT 与表 4-1 对不上，且 D4a 符号相反。

根因已经读到源码层：`1_Code/DDM_Core/_scratch/_spe_baseline_load.py:186`
里 ``n_timeout = int((d["Correct"] == 0).sum())`` —— 变量名叫 timeout，
算的却是 **1 − 正确率**（错误＋遗漏的合并）。表 8-4 的"超时率"整列因此
是错误率，摘要把它当"超时/遗漏"引用，两套数字就并存了。

本脚本的作用
============
把**每一列数字的口径写死在代码里**，从 `2_Data/Real_Data/EXP_data_combined.csv`
（88 人 × 520 试次 = 45,760 行）重算，逐组对每个候选口径给一个值，
让人能指着某一列说"论文那个数来自这里"。

口径定义（D1–D6，互不替代）
--------------------------
D1 ``p_omit``           = mean(omission)，即 `Response == ''`。**这才是遗漏/超时**。
D2 ``p_err_all``        = 1 − mean(ACC)，全部试次。= 表 8-4「超时率」实际在算的东西。
D3 ``acc_responded``    = mean(ACC | responded)，只在不含遗漏的试次上。
D4 ``dRT_all``          = mean(RT_other) − mean(RT_self)，**正确试次、不限 RT 窗**。
D5 ``dRT_win``          = 同上，但只取 ``150 ≤ RT ≤ T+W``（表 8-4 的口径）。
D6 ``dACC``             = mean(ACC_self) − mean(ACC_other)，全部试次。
   所有 ΔRT/ΔACC 均为 **other − self / self − other**，正值 = 自我更快 / 更准。

用法
----
    python -X utf8 verify_thesis_tables.py                 # 打印 + 写 markdown
    python -X utf8 verify_thesis_tables.py --keep 88       # 含被剔除的 group2/11
    python -X utf8 verify_thesis_tables.py --out <path.md>
"""

from __future__ import annotations

import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMBINED = ROOT / "2_Data" / "Real_Data" / "EXP_data_combined.csv"

#: 被剔除的被试：`2_Data/Real_Data/Excluded/README.md` —— 中途卡死重入后按键映射记错
EXCLUDED = {(2, 11)}

#: 组号 → 设计点（P 练习试次 / T 展示 ms / W 反应窗 ms）。与
#: `2_Data/Real_Data/HDDM_Ready/` 的文件名、`_spe_baseline_load.py:160-164`
#: 的 DESIGN_LABEL 三方一致。
DESIGN = {
    1: (0, 30, 300), 2: (0, 30, 600), 3: (120, 30, 600), 4: (120, 80, 600),
    5: (8, 100, 1100), 6: (120, 500, 1500), 7: (120, 30, 800), 8: (120, 80, 800),
}

#: 表 8-4 的 D 标签（顺序按 W 排列，便于看单调性）
D_LABEL = {1: "D1", 2: "D2", 3: "D3a", 4: "D4a", 7: "D3b", 8: "D4b", 5: "D5", 6: "D6"}

MIN_RT_MS = 150.0
MIN_CELL = 5

#: 论文表 8-4 的 ΔRT（ms，other − self，正 = 自我更快），来源 `_v51_正文.md` 表 8-4。
#: 键 = 组号（不是 D 标签），值 = 论文里的数字，用于反查它出自哪个口径。
TABLE84 = {1: -3.3, 2: 9.7, 3: -16.0, 4: -0.7, 7: 17.8, 8: 21.9, 5: 47.1, 6: 62.6}

#: 论文表 4-1 的 ΔRT（ms，仅记录审计中确认存在的四格）。
TABLE41 = {2: 17.05, 4: 0.98, 7: 10.16, 8: 11.62}


def load(path: Path = COMBINED) -> list[dict]:
    """读 combined CSV，只保留 formal 阶段。"""
    rows: list[dict] = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            if (r.get("stage") or "formal").strip() != "formal":
                continue
            rows.append(r)
    return rows


def _num(s: str | None) -> float | None:
    if s is None:
        return None
    s = s.strip()
    if not s or s.lower() in {"na", "nan", "n/a"}:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def _mean(xs: list[float]) -> float:
    return statistics.fmean(xs) if xs else float("nan")


def group_stats(rows: list[dict], keep_all: bool) -> dict[int, dict]:
    """逐组算 D1–D6，外加被试级 ΔRT 均值（表 8-4 是先被试后组平均）。"""
    by_g: dict[int, list[dict]] = defaultdict(list)
    for r in rows:
        g = int(float(r["groupID"]))
        sid = int(float(r["subjectID"]))
        if not keep_all and (g, sid) in EXCLUDED:
            continue
        by_g[g].append(r)

    out: dict[int, dict] = {}
    for g, rs in sorted(by_g.items()):
        T, W = DESIGN[g][1], DESIGN[g][2]
        subjects = sorted({int(float(r["subjectID"])) for r in rs})
        n_trial = len(rs)

        responded = [r for r in rs if (_num(r["omission"]) or 0) == 0]
        acc_all = [float(r["ACC"]) for r in rs if _num(r.get("ACC")) is not None]
        acc_resp = [float(r["ACC"]) for r in responded if _num(r.get("ACC")) is not None]

        # D4/D5/D6：均按「身份」二分（Identity 列：Self / Stranger）
        def sel(window: bool, correct_only: bool = True) -> tuple[list[float], list[float]]:
            s, o = [], []
            for r in responded:
                if correct_only and float(r["ACC"] or 0) != 1.0:
                    continue
                rt = _num(r.get("RT_ms"))
                if rt is None:
                    continue
                if window and not (MIN_RT_MS <= rt <= T + W):
                    continue
                (s if r["Identity"].strip().lower() == "self" else o).append(rt)
            return s, o

        s_all, o_all = sel(window=False)
        s_win, o_win = sel(window=True)

        # D7：再加「只取匹配试次」——用于对齐表 4-1（研究一口径）
        s_m, o_m = [], []
        for r in responded:
            if float(r["ACC"] or 0) != 1.0 or r["Matching"].strip().lower() != "matching":
                continue
            rt = _num(r.get("RT_ms"))
            if rt is None or not (MIN_RT_MS <= rt <= T + W):
                continue
            (s_m if r["Identity"].strip().lower() == "self" else o_m).append(rt)

        # 被试级 ΔRT（表 8-4 口径 D5 的"先被试后组"版本）
        per_subj = []
        subj_rt: dict[int, dict[str, list[float]]] = defaultdict(lambda: {"self": [], "other": []})
        for r in responded:
            if float(r["ACC"] or 0) != 1.0:
                continue
            rt = _num(r.get("RT_ms"))
            if rt is None or not (MIN_RT_MS <= rt <= T + W):
                continue
            key = "self" if r["Identity"].strip().lower() == "self" else "other"
            subj_rt[int(float(r["subjectID"]))][key].append(rt)
        n_cell_short = 0
        for sid, dd in subj_rt.items():
            if len(dd["self"]) < MIN_CELL or len(dd["other"]) < MIN_CELL:
                n_cell_short += 1
                continue
            per_subj.append(statistics.fmean(dd["other"]) - statistics.fmean(dd["self"]))

        acc_s = [float(r["ACC"]) for r in rs if r["Identity"].strip().lower() == "self" and _num(r.get("ACC")) is not None]
        acc_o = [float(r["ACC"]) for r in rs if r["Identity"].strip().lower() == "stranger" and _num(r.get("ACC")) is not None]

        out[g] = {
            "design": DESIGN[g],
            "label": D_LABEL[g],
            "n_subj": len(subjects),
            "n_trial": n_trial,
            "p_omit": _mean([float(_num(r["omission"]) or 0) for r in rs]),
            "p_err_all": 1.0 - _mean(acc_all),
            "acc_all": _mean(acc_all),
            "acc_responded": _mean(acc_resp),
            "n_rt_all": len(s_all) + len(o_all),
            "dRT_all": _mean(o_all) - _mean(s_all),
            "dRT_win": _mean(o_win) - _mean(s_win),
            "dRT_subj_win": _mean(per_subj),
            "dRT_match": _mean(o_m) - _mean(s_m),
            "n_rt_match": len(s_m) + len(o_m),
            "n_cell_short": n_cell_short,
            "dACC": _mean(acc_s) - _mean(acc_o),
            "n_resp": len(responded),
        }
    return out


def fmt_row(g: int, d: dict) -> str:
    p, t, w = d["design"]
    return (
        f"| {d['label']} (G{g}) | {p} / {t} / {w} | {d['n_subj']} | {d['n_trial']} | "
        f"{100 * d['p_omit']:.1f}% | {100 * d['p_err_all']:.1f}% | {d['acc_all']:.3f} | "
        f"{100 * d['acc_responded']:.1f}% | {d['dRT_all']:+.1f} | {d['dRT_win']:+.1f} | "
        f"{d['dRT_subj_win']:+.1f} | {d['dRT_match']:+.1f} | {d['dACC']:+.3f} |"
    )


HEADER = (
    "| 设计 | P / T / W | n | 试次 | D1 遗漏率 | D2 1−ACC | 正确率 | D3 已答正确率 | "
    "D4 ΔRT(不限窗) | D5 ΔRT(窗内·合并) | D5′ ΔRT(窗内·被试均) | D7 ΔRT(窗内·仅匹配) | D6 ΔACC |\n"
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|"
)


def monotone(vals: list[tuple[int, float]]) -> str:
    """按 W 排序后是否单调（只报方向，不报显著性）。"""
    vs = sorted(vals)
    seq = [v for _, v in vs]
    inc = all(b >= a for a, b in zip(seq, seq[1:]))
    dec = all(b <= a for a, b in zip(seq, seq[1:]))
    return "单调↑" if inc else ("单调↓" if dec else "非单调")


def per_subject_drt(rows: list[dict], keep_all: bool, group: int) -> list[tuple[int, int, int, float]]:
    """单组逐被试 ΔRT（窗内、正确、全试次）：(subjectID, n_self, n_other, ΔRT)。

    用于解释「合并 vs 被试均」为何能差 20–30 ms —— 那是权重问题，不是数据问题。
    """
    tmp = group_stats(
        [r for r in rows if int(float(r["groupID"])) == group], keep_all=keep_all
    )
    _ = tmp  # 只为触发同一套过滤；真正的逐被试值在下面重算
    T, W = DESIGN[group][1], DESIGN[group][2]
    acc: dict[int, dict[str, list[float]]] = defaultdict(lambda: {"self": [], "other": []})
    for r in rows:
        if int(float(r["groupID"])) != group:
            continue
        sid = int(float(r["subjectID"]))
        if not keep_all and (group, sid) in EXCLUDED:
            continue
        if (_num(r["omission"]) or 0) != 0 or float(r["ACC"] or 0) != 1.0:
            continue
        rt = _num(r.get("RT_ms"))
        if rt is None or not (MIN_RT_MS <= rt <= T + W):
            continue
        key = "self" if r["Identity"].strip().lower() == "self" else "other"
        acc[sid][key].append(rt)
    out = []
    all_s: list[float] = []
    all_o: list[float] = []
    for sid, dd in sorted(acc.items()):
        if not dd["self"] or not dd["other"]:
            continue
        all_s += dd["self"]
        all_o += dd["other"]
        out.append((sid, len(dd["self"]), len(dd["other"]),
                    statistics.fmean(dd["other"]) - statistics.fmean(dd["self"])))
    pooled = (statistics.fmean(all_o) - statistics.fmean(all_s)) if all_s and all_o else float("nan")
    return out, pooled


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--keep", type=int, default=87, choices=[87, 88], help="87=剔除 group2/11（论文口径）")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--detail", type=int, default=0, help="额外打印该组号（1–8）的逐被试 ΔRT")
    args = ap.parse_args(argv)

    rows = load()
    stats = group_stats(rows, keep_all=(args.keep == 88))

    tot_n = sum(d["n_subj"] for d in stats.values())
    tot_trial = sum(d["n_trial"] for d in stats.values())
    lines = [
        f"# 表 3-1 / 4-1 / 8-4 核验（n = {args.keep} 人口径）",
        "",
        f"- 来源：`2_Data/Real_Data/EXP_data_combined.csv`（formal 阶段）",
        f"- 纳入 {tot_n} 人 / {tot_trial} 试次；剔除清单见 `2_Data/Real_Data/Excluded/README.md`",
        "- 符号约定：ΔRT = other − self（**正 = 自我更快**）；ΔACC = self − other（正 = 自我更准）",
        "",
        HEADER,
    ]
    for g, d in stats.items():
        lines.append(fmt_row(g, d))

    # 单调性：按 W 排序
    by_w = sorted(((d["design"][2], d["dRT_win"]) for d in stats.values()))
    ptr = sorted(((d["design"][2], 100 * d["p_omit"]) for d in stats.values()))
    lines += [
        "",
        "## 单调性检查（按 W 升序，取 D5 窗内口径与 D1 遗漏率）",
        "",
        "- W 序列： " + " → ".join(f"{w}" for w, _ in by_w),
        "- ΔRT： " + " → ".join(f"{v:+.1f}" for _, v in by_w) + f"  ⇒ **{monotone(by_w)}**",
        "- 遗漏率： " + " → ".join(f"{v:.1f}%" for _, v in ptr) + f"  ⇒ **{monotone(ptr)}**",
        "",
        "## 判定一：遗漏 vs 错误（C1 / C2 的真身）",
        "",
        "| 论文数字 | 本次重算 | 判定 |",
        "|---|---|---|",
    ]

    g1, g6 = stats[1], stats[6]
    lines += [
        f"| 表 3-1 G1 遗漏 72.3% | D1 = {100 * g1['p_omit']:.1f}% | "
        + ("✅ 对得上（D1 口径）" if abs(100 * g1["p_omit"] - 72.3) < 2.5 else "❌ 对不上") + " |",
        f"| 摘要 W=300 遗漏 85.8% | D2 = {100 * g1['p_err_all']:.1f}%（1−ACC） | "
        + ("⚠️ 是 1−正确率，不是遗漏" if abs(100 * g1["p_err_all"] - 85.8) < 1.5 else "❌ 两口径都不符") + " |",
        f"| 表 3-1 G6 遗漏 6.7% | D1 = {100 * g6['p_omit']:.1f}% | "
        + ("✅ 对得上（D1 口径）" if abs(100 * g6["p_omit"] - 6.7) < 1.5 else "❌ 对不上") + " |",
        f"| 表 8-4 D6 超时 12.9% | D2 = {100 * g6['p_err_all']:.1f}%（1−ACC） | "
        + ("⚠️ 是 1−正确率，不是超时" if abs(100 * g6["p_err_all"] - 12.9) < 2.5 else "❌ 两口径都不符") + " |",
        "",
        "## 判定二：ΔRT 的两张表各自对应哪个口径（C3）",
        "",
        "逐个论文数字找出「最接近的那一列」，差值就是该表的口径偏差。",
        "",
        "| 表 | 设计 | 论文值 | 最接近的口径 | 该口径值 | 差 |",
        "|---|---|---|---|---|---|",
    ]

    cols = [("D4 不限窗·合并", "dRT_all"), ("D5 窗内·合并", "dRT_win"),
            ("D5′ 窗内·被试均", "dRT_subj_win"), ("D7 窗内·仅匹配", "dRT_match")]
    for tbl, targets in (("表 8-4", TABLE84), ("表 4-1", TABLE41)):
        for g, want in targets.items():
            if g not in stats:
                continue
            best = min(cols, key=lambda c: abs(stats[g][c[1]] - want))
            got = stats[g][best[1]]
            lines.append(
                f"| {tbl} | {stats[g]['label']} | {want:+.2f} | {best[0]} | {got:+.1f} | {got - want:+.1f} |"
            )

    if args.detail:
        lines += ["", f"## 逐被试 ΔRT（G{args.detail}，窗内·正确·全试次）", "",
                  "| subjectID | n_self | n_other | ΔRT |", "|---|---|---|---|"]
        vals, pooled = per_subject_drt(rows, args.keep == 88, args.detail)
        for sid, ns, no, v in vals:
            lines.append(f"| {sid} | {ns} | {no} | {v:+.1f} |")
        if vals:
            vs = [v for *_, v in vals]
            lines.append(f"| **均值** | | | **{statistics.fmean(vs):+.1f}** |")
            lines.append(f"| **中位** | | | **{statistics.median(vs):+.1f}** |")
            lines.append(f"| **合并(试次加权)** | | | **{pooled:+.1f}** |")

    text = "\n".join(lines) + "\n"
    print(text)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"[写出] {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
