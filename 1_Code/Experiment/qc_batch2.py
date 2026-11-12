"""qc_batch2.py —— 第二批（2026-11-07/08 收录）数据的批次体检：能不能和老批合并。

为什么需要单独一支
------------------
2026-11-08 盘点发现 `2_Data/Real_Data/New_Design/Condition 1..4` 下的被试文件从
17 份涨到 34 份（10 月下旬那批 20 份 + 11 月新收 14 份）。合并前必须先回答四件事：

1. **同一套程序吗**：25 列表头是否逐字相同、`stage` 取值是否只有 practice/formal；
2. **同一套设计吗**：每人 P/T/W 的唯一值、每个单元的重复数是否与定稿一致
   （预期 P 在组间 4 水平、T 4 水平 × W 3 水平在被试内、每单元 12 次）；
3. **有没有系统性的批次差**：遗漏率、已答正确率、RT 中位、抢按与「刺激期内按键」
   的比例，10 月批与 11 月批是否在同一分布里；
4. **谁能进 Stage 8**：剔除口径（`rt < 0.20 s` 与 `|stimulus_dur_actual − T| > 16.7 ms`）
   吃掉的试次占比，与既有报告是否一致。

口径全部**复用** `read_formal_data`（匹配键、抢按下限、刺激期内按键判定都在那里，
README 与 `_scratch/_probe_*` 有依据），本文不重新实现——重新实现就等于制造第二套口径。

只打印，不写盘
--------------
本会话的沙箱不允许 Python 子进程写 `2_Data/` 与 `5_Reference/`（`PermissionError`
+ `[sandbox: file access denied under workspace-write mode]`）。所以本脚本一律
`print`，要落盘由宿主工具写 Markdown。

用法
----
    python -X utf8 1_Code/Experiment/qc_batch2.py
    python -X utf8 1_Code/Experiment/qc_batch2.py --detail
    python -X utf8 1_Code/Experiment/qc_batch2.py --cond 3
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent          # 1_Code/Experiment
_ROOT = _HERE.parents[1]                         # 仓库根
for _p in (str(_HERE), str(_HERE.parent / "DDM_Core")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import read_formal_data as rfd                   # noqa: E402

#: 新数据根目录（Condition 1..4 在这里；老批同一路径下、只差文件时间）
ND_ROOT = _ROOT / "2_Data" / "Real_Data" / "New_Design"

#: 批次分界：10 月那批（10-21 至 10-24）与 11 月新收（11-07 起）
BATCH_SPLIT = datetime(2026, 11, 1).timestamp()

#: 定稿设计（`gen_model_data.py` 的 P_LEVELS / T_LEVELS / W_LEVELS）
EXPECT_P = {1: 0.0, 2: 8.0, 3: 32.0, 4: 120.0}
EXPECT_T = [2 / 60, 5 / 60, 9 / 60, 15 / 60]     # 33.3 / 83.3 / 150 / 250 ms
EXPECT_W = [48 / 60, 72 / 60, 108 / 60]          # 800 / 1200 / 1800 ms
EXPECT_N_CELL = 4 * 3 * 2 * 2                     # T×W×身份×匹配 = 48
EXPECT_REP = 12                                   # 每单元重复
EXPECT_N_FORMAL = EXPECT_N_CELL * EXPECT_REP      # 576


# ---------------------------------------------------------------- 发现文件
def discover(conds: list[int]) -> list[tuple[int, Path]]:
    """返回 [(condition, path)]，按 condition、再按文件名末尾的序号排序。"""
    out: list[tuple[int, Path]] = []
    for cond in conds:
        d = ND_ROOT / f"Condition {cond}"
        if not d.is_dir():
            continue
        files = list(d.glob(f"EXP_data_group{cond}_*.csv"))

        def _idx(q: Path) -> int:
            try:
                return int(q.stem.rsplit("_", 1)[1])
            except (IndexError, ValueError):
                return 0

        for p in sorted(files, key=_idx):
            out.append((cond, p))
    return out


def batch_of(p: Path) -> str:
    """按文件 mtime 判批次（文件名序号不足以区分：老批 1–5、新批 6 起，但不保证）。"""
    ts = p.stat().st_mtime
    return "B1_10月" if ts < BATCH_SPLIT else "B2_11月"


# ---------------------------------------------------------------- 单人指标
def subject_metrics(cond: int, p: Path) -> dict:
    """读一份文件，算出体检指标。口径全部来自 `read_formal_data`。"""
    rec, rep = rfd.load_file(p, stage="formal")
    row: dict = {"cond": cond, "file": p.name, "batch": batch_of(p)}
    if not rec:
        row["error"] = rep.get("error", "读取失败")
        return row

    tr = rfd.to_trials(rec)
    _, frep = rfd.fit_ready(tr, rec=rec)          # 只看剔除报告，不替换数据

    om = np.asarray(tr["omission"], dtype=bool)
    resp = ~om
    rt = np.asarray(tr["rt"], dtype=float)
    corr = np.asarray(rec["Correct"], dtype=float)
    T = np.asarray(tr["T"], dtype=float)
    W = np.asarray(tr["W"], dtype=float)
    P = np.asarray(tr["P"], dtype=float)
    is_self = np.asarray(tr["is_self"], dtype=float)
    is_match = np.asarray(tr["is_match"], dtype=int)

    # 单元计数：T×W×身份×匹配
    cells: list[int] = []
    for t in np.unique(np.round(T, 5)):
        for w in np.unique(np.round(W, 5)):
            for s in (0, 1):
                for m in (0, 1):
                    sel = (np.round(T, 5) == t) & (np.round(W, 5) == w) & \
                          (is_self == s) & (is_match == m)
                    cells.append(int(sel.sum()))

    row.update({
        "subject": int(rec["subjectID"]),
        "group": int(rec["groupID"]),
        "matchKey": rec["matchKey"],
        "n_raw": int(rep.get("n_raw", 0)),
        "n_formal": int(rep.get("n_stage", 0)),
        "n_practice": int(rep.get("n_raw", 0)) - int(rep.get("n_stage", 0)),
        "stages": "|".join(rep.get("stages_present", [])),
        "P_u": np.unique(np.round(P, 3)).tolist(),
        "n_T": int(np.unique(np.round(T, 5)).size),
        "n_W": int(np.unique(np.round(W, 5)).size),
        "n_cells": int(sum(1 for c in cells if c > 0)),
        "cell_min": int(min(cells)) if cells else 0,
        "cell_max": int(max(cells)) if cells else 0,
        "p_omit": float(om.mean()) if om.size else float("nan"),
        "p_timeout_field": float(np.nanmean(np.asarray(rec["timeout"], float))),
        "p_premature": float(np.nanmean(np.asarray(rec["premature_press"], float))),
        "acc_resp": float(np.nanmean(corr[resp])) if resp.any() else float("nan"),
        # 全试次正确率 = 正确条数 / 全部 formal 试次（遗漏按“不正确”计入分母）
        "acc_all": float((corr == 1).sum() / max(int(corr.size), 1)),
        "rt_med_correct": float(np.nanmedian(rt[resp & (corr == 1)])) if (resp & (corr == 1)).any() else float("nan"),
        "p_rt_lt_T": float((resp & (rt < T)).sum() / max(int(resp.sum()), 1)),
        "drop_pct": float(frep.get("pct_of_responded", float("nan"))),
        "n_drop_slow": int(frep.get("n_dropped_slow", 0)),
        "n_drop_dev": int(frep.get("n_dropped_dev", 0)),
        "n_kept": int(frep.get("n_kept", 0)),
    })
    return row


# ---------------------------------------------------------------- 打印
def fmt(v, nd: int = 3) -> str:
    if isinstance(v, float):
        if not np.isfinite(v):
            return "—"
        return f"{v:.{nd}f}"
    return str(v)


def print_files(rows: list[dict]) -> None:
    print("\n## 一、逐文件（设计与规模）")
    print("| Cond | 文件 | 批次 | 行数 | formal | 练习 | stage 取值 | P | T 档 | W 档 | 单元数 | 单元内最少 |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        if "error" in r:
            print(f"| {r['cond']} | {r['file']} | {r['batch']} | ⛔ {r['error']} | | | | | | | |")
            continue
        print("| {cond} | {file} | {batch} | {n_raw} | {n_formal} | {n_practice} | {stages} | {P} | {nT} | {nW} | {nc} | {cmin} |".format(
            cond=r["cond"], file=r["file"], batch=r["batch"], n_raw=r["n_raw"],
            n_formal=r["n_formal"], n_practice=r["n_practice"], stages=r["stages"],
            P=",".join(f"{x:g}" for x in r["P_u"]), nT=r["n_T"], nW=r["n_W"],
            nc=r["n_cells"], cmin=r["cell_min"]))


def agg(rows: list[dict]) -> dict:
    ok = [r for r in rows if "error" not in r]
    if not ok:
        return {}

    def m(k: str) -> float:
        return float(np.nanmean([r[k] for r in ok]))

    return {
        "n": len(ok),
        "omit": m("p_omit"),
        "acc_resp": m("acc_resp"),
        "acc_all": m("acc_all"),
        "rt": m("rt_med_correct"),
        "premature": m("p_premature"),
        "timeout": m("p_timeout_field"),
        "rt_lt_T": m("p_rt_lt_T"),
        "drop": m("drop_pct"),
        "dev": m("n_drop_dev"),
        "kept": m("n_kept"),
        "cells": float(np.mean([r["n_cells"] for r in ok])),
        "cmin": float(np.min([r["cell_min"] for r in ok])),
    }


def print_batches(rows: list[dict], conds: list[int]) -> None:
    print("\n## 二、按 Condition × 批次汇总（均值）")
    print("| Cond | 批次 | n | 遗漏率 | 已答正确率 | 全试次正确率 | RT 中位(s) | 抢按字段 | 超时字段 | P(RT<T) | 拟合前剔除 | 刺激期内按键 | 保留试次 | 单元数 | 单元内最少 |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for cond in conds:
        for b in ("B1_10月", "B2_11月"):
            sub = [r for r in rows if r["cond"] == cond and r["batch"] == b]
            a = agg(sub)
            if not a:
                print(f"| {cond} | {b} | 0 | — | — | — | — | — | — | — | — | — | — | — | — |")
                continue
            print("| {cond} | {b} | {n} | {omit} | {acc_resp} | {acc_all} | {rt} | {premature} | {timeout} | {rlt} | {drop}% | {dev} | {kept} | {cells} | {cmin} |".format(
                cond=cond, b=b, n=a["n"], omit=f"{a['omit']*100:.1f}%",
                acc_resp=fmt(a["acc_resp"]), acc_all=fmt(a["acc_all"]),
                rt=fmt(a["rt"], 3), premature=fmt(a["premature"]),
                timeout=fmt(a["timeout"]), rlt=fmt(a["rt_lt_T"]),
                drop=fmt(a["drop"], 1), dev=fmt(a["dev"], 0),
                kept=fmt(a["kept"], 0), cells=fmt(a["cells"], 1),
                cmin=fmt(a["cmin"], 0)))


def print_checks(rows: list[dict]) -> None:
    ok = [r for r in rows if "error" not in r]
    print("\n## 三、硬检查（不通过 = 不能直接合并）")
    problems: list[str] = []

    # 1. stage 取值（P=0 的组本来就没有练习段，只应有 formal）
    bad_stage = [r["file"] for r in ok
                 if r["stages"] != ("formal" if r["P_u"] == [0.0] else "formal|practice")]
    if bad_stage:
        problems.append(f"stage 取值异常（P=0 应只有 formal，否则应 formal|practice）：{', '.join(bad_stage[:5])}")

    # 1b. 练习试次数是否等于 P（P 的定义就落在这一点上）
    bad_prac = [(r["file"], r["n_practice"], r["P_u"]) for r in ok
                if int(r["n_practice"]) != int(r["P_u"][0])]
    if bad_prac:
        problems.append("练习试次数 ≠ P：" +
                        ", ".join(f"{f}={n}次/P={p}" for f, n, p in bad_prac[:8]))

    # 2. 试次数
    bad_n = [(r["file"], r["n_formal"]) for r in ok if r["n_formal"] != EXPECT_N_FORMAL]
    if bad_n:
        problems.append(f"formal 试次数不等于 {EXPECT_N_FORMAL}：" +
                        ", ".join(f"{f}={n}" for f, n in bad_n[:8]))

    # 3. 设计水平
    for r in ok:
        want = EXPECT_P[r["cond"]]
        if r["P_u"] != [want]:
            problems.append(f"{r['file']} 的 P 唯一值 {r['P_u']} ≠ 该 Condition 的 {want:g}")
        if r["n_T"] != len(EXPECT_T) or r["n_W"] != len(EXPECT_W):
            problems.append(f"{r['file']} 的 T/W 档数 {r['n_T']}/{r['n_W']} ≠ 4/3")

    # 4. 单元完整度
    bad_cell = [(r["file"], r["n_cells"], r["cell_min"]) for r in ok
                if r["n_cells"] != EXPECT_N_CELL or r["cell_min"] < EXPECT_REP]
    if bad_cell:
        problems.append("单元不完整（应为 48 单元 × 每格 ≥12）：" +
                        ", ".join(f"{f}={c}格/最少{m}" for f, c, m in bad_cell[:8]))

    # 5. 被试号重复
    seen: dict[tuple[int, int], list[str]] = {}
    for r in ok:
        seen.setdefault((r["cond"], r["subject"]), []).append(r["file"])
    dup = {k: v for k, v in seen.items() if len(v) > 1}
    if dup:
        problems.append("同一 Condition 内被试号重复：" +
                        ", ".join(f"cond{c}/s{s}←{'+'.join(v)}" for (c, s), v in list(dup.items())[:5]))

    if problems:
        for i, t in enumerate(problems, 1):
            print(f"{i}. ⛔ {t}")
    else:
        print("✅ 五项硬检查全部通过：stage 取值、formal 试次数、P/T/W 档数、48 单元完整度、被试号无重复。")


def print_reps(rows: list[dict]) -> None:
    """每单元重复数的分布（只统计 formal）。"""
    print("\n## 四、每单元重复数分布（期望 = 12）")
    hist: dict[int, int] = {}
    for r in rows:
        if "error" in r:
            continue
        for k in ("cell_min", "cell_max"):
            pass
    mins = [r["cell_min"] for r in rows if "error" not in r]
    maxs = [r["cell_max"] for r in rows if "error" not in r]
    for v in mins + maxs:
        hist[v] = hist.get(v, 0) + 1
    for v in sorted(hist):
        tag = " ✅" if v == EXPECT_REP else ""
        print(f"- 每单元 {v:>3} 次：{hist[v]} 人次{tag}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="第二批数据批次体检（只打印）")
    ap.add_argument("--cond", type=int, nargs="*", default=[1, 2, 3, 4])
    ap.add_argument("--detail", action="store_true", help="再打印逐人被试的关键指标")
    args = ap.parse_args(argv)

    conds = sorted(set(args.cond))
    items = discover(conds)
    if not items:
        print(f"⛔ 在 {ND_ROOT} 下没找到任何 EXP_data_group*.csv")
        return 1

    rows = [subject_metrics(c, p) for c, p in items]
    n_bad = sum(1 for r in rows if "error" in r)

    print(f"# 第二批数据体检（{datetime.now():%Y-%m-%d %H:%M}）")
    print(f"根目录：{ND_ROOT}")
    print(f"发现 {len(rows)} 份文件（读取失败 {n_bad} 份）；批次分界 = {datetime.fromtimestamp(BATCH_SPLIT):%Y-%m-%d}")

    print_files(rows)
    print_batches(rows, conds)
    print_checks(rows)
    print_reps(rows)

    if args.detail:
        print("\n## 五、逐被试明细")
        cols = ["cond", "file", "batch", "n_formal", "p_omit", "acc_resp", "rt_med_correct",
                "p_rt_lt_T", "drop_pct", "n_drop_dev", "n_cells", "cell_min"]
        print("| " + " | ".join(cols) + " |")
        print("|" + "---|" * len(cols))
        for r in rows:
            if "error" in r:
                continue
            print("| " + " | ".join(
                fmt(r[c]) if not isinstance(r[c], float) else fmt(r[c])
                for c in cols) + " |")

    print("\n## 六、怎么读这张表")
    print("- 「抢按字段 / 超时字段」是程序自己记的标记；「拟合前剔除」是 Stage 8 真正会扔掉的试次"
          "（`rt < 200 ms` 与 `|stimulus_dur_actual − T| > 16.7 ms` 两条），两个数不必相等。")
    print("- `P(RT<T)` 若接近 0，说明「刺激期内按键」在时间轴上几乎不存在，"
          "这与论文 §3.4 的判别线说明一致（见 `假设_模型_参数_对照_v1.md` 的 P(RT<T)=0.0000）。")
    print("- 批次差的判读：只看 11 月批是否落在 10 月批的分布里；单点差异不做统计检验（n 太小）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
