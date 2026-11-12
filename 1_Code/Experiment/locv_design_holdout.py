"""locv_design_holdout.py —— 设计点留出预测：没参与拟合的设计点能不能预测出来。

为什么做这件事
--------------
论文题目承诺「参数预测与验证」，而既有验证都在同一批数据内做（LOCV 对被试、参数恢复、PPC）。
答辩上最硬的一问是：「举一处你没用来拟合的设计点上预测成功的证据」。
新设计（每人 4 T × 3 W，576 试次）第一次让这个问题能在被试内部回答。

三档留出（信度与颗粒度的权衡）
------------------------------
细网格 (T×W)   12 个单元，每单元约 24 试次/身份 → 噪声很大，只能算「上限诊断」
留一个 W 档    3 档，每档约 96 试次/身份 → 用另 2 档线性拟合，预测被留那一档（两端属外推）
留一个 T 档    4 档，每档约 72 试次/身份 → 用另 3 档在 log T 上拟合，预测被留那一档

预测的目标量
------------
drt  ΔRT = RT_self − RT_other（正确且已答，ms；**负值 = 自我更快 = SPE 为正**）
dacc ΔACC = ACC_self − ACC_other（已答内，百分点）
omit 遗漏率（%）
mrt  平均 RT（正确且已答，ms）
acc  已答正确率（%）

模型
----
M0   只用该被试其余单元/档的均值        —— 「设计参数不带信息」的基线
M1   加性主效应                          —— cell: 1+logT+W；W 档: 1+W；T 档: 1+logT
M2   加交互（cell）/ 二次（T 档）        —— 看多一个自由度会不会更好
M3   再加 logT²（仅 cell 档）            —— 过度参数化对照

为什么必须报噪声地板
--------------------
每个单元/档的均值由有限试次撑着，本身有抽样误差。若不做这一步，任何预测失败都会被误读成
「模型不行」。本脚本用解析标准误给出噪声地板：
    Var(ΔRT) = Var(rt_self)/n_self + Var(rt_other)/n_other
    rel_est  = max(0, 1 − mean(SE²)/Var(观测值跨单元))
    r_max    = sqrt(rel_est)
并报 r/r_max —— 模型真正吃到的「可预测部分」。

只打印，不写盘（沙箱不允许 Python 子进程写 2_Data/ 与 5_Reference/）。

用法
----
    python -X utf8 1_Code/Experiment/locv_design_holdout.py
    python -X utf8 1_Code/Experiment/locv_design_holdout.py --levels cell,W,T --targets drt,dacc
    python -X utf8 1_Code/Experiment/locv_design_holdout.py --max-omit 0.35 --min-acc 0.55
"""
from __future__ import annotations

import argparse
import math
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _p in (str(_HERE), str(_HERE.parent / "DDM_Core")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import read_formal_data as rfd                   # noqa: E402

ND_ROOT = _ROOT / "2_Data" / "Real_Data" / "New_Design"
BATCH_SPLIT = datetime(2026, 11, 1).timestamp()
P_OF_COND = {1: 0, 2: 8, 3: 32, 4: 120}

TARGET_INFO = {
    "drt":  "ΔRT = RT_self − RT_other（ms，负=自我更快）",
    "dacc": "ΔACC = ACC_self − ACC_other（百分点）",
    "omit": "遗漏率（%）",
    "mrt":  "平均 RT（ms，正确且已答）",
    "acc":  "已答正确率（%）",
}


# ---------------------------------------------------------------- 读取
def load_subject(path: Path) -> dict | None:
    """读一份文件 → 试次级数组。口径与 Stage 8 一致：剔抢按(<0.20 s)与刺激期内按键。"""
    rec, _ = rfd.load_file(path, stage="formal")
    if not rec:
        return None
    tr = rfd.to_trials(rec)
    kept, _ = rfd.fit_ready(tr, rec=rec)

    rt_s = np.asarray(tr["rt"], float)
    responded_all = ~np.asarray(tr["omission"], bool)
    keep = ~((responded_all & (rt_s < rfd.RT_FLOOR)) | rfd.dev_mask(tr, rec))

    d = {
        "path": path,
        "cond": int(rec["groupID"]),
        "subject": int(rec["subjectID"]),
        "batch": "B1" if path.stat().st_mtime < BATCH_SPLIT else "B2",
        "rt": np.asarray(tr["rt"], float)[keep] * 1000.0,
        "T": np.asarray(tr["T"], float)[keep] * 1000.0,
        "W": np.asarray(tr["W"], float)[keep] * 1000.0,
        "is_self": (np.asarray(tr["is_self"], float)[keep] == 1.0),
        "omission": np.asarray(tr["omission"], bool)[keep],
        "correct": (np.asarray(rec["Correct"], float)[keep] == 1.0),
        "order": np.arange(int(keep.sum())),
    }
    d["responded"] = ~d["omission"]
    if d["rt"].size != d["correct"].size:      # 保险：掩码必须同步
        raise RuntimeError(f"掩码长度不一致 {path}")
    return d


def targets_from_mask(d: dict, m: np.ndarray) -> dict:
    """一个单元/档上的目标量 + 解析标准误。"""
    rt = d["rt"][m]
    sel = d["is_self"][m]
    resp = d["responded"][m]
    corr = d["correct"][m]

    out = {}
    # ΔRT
    a = rt[sel & resp & corr]
    b = rt[~sel & resp & corr]
    if a.size >= 5 and b.size >= 5:
        out["drt"] = float(a.mean() - b.mean())
        out["drt_se"] = float(math.sqrt(a.var(ddof=1) / a.size + b.var(ddof=1) / b.size))
    else:
        out["drt"] = out["drt_se"] = np.nan
    # ΔACC（已答内）
    na, nb = int((sel & resp).sum()), int((~sel & resp).sum())
    if na >= 5 and nb >= 5:
        pa = float(corr[sel & resp].mean())
        pb = float(corr[~sel & resp].mean())
        out["dacc"] = (pa - pb) * 100.0
        out["dacc_se"] = 100.0 * math.sqrt(pa * (1 - pa) / na + pb * (1 - pb) / nb)
    else:
        out["dacc"] = out["dacc_se"] = np.nan
    # 遗漏率
    n = int(m.sum())
    p = float(d["omission"][m].mean()) if n else np.nan
    out["omit"] = 100.0 * p
    out["omit_se"] = 100.0 * math.sqrt(max(p * (1 - p), 1e-12) / n) if n else np.nan
    # 平均 RT（正确且已答）
    r = rt[resp & corr]
    if r.size >= 5:
        out["mrt"] = float(r.mean())
        out["mrt_se"] = float(r.std(ddof=1) / math.sqrt(r.size))
    else:
        out["mrt"] = out["mrt_se"] = np.nan
    # 已答正确率
    nr = int(resp.sum())
    if nr >= 5:
        q = float(corr[resp].mean())
        out["acc"] = 100.0 * q
        out["acc_se"] = 100.0 * math.sqrt(q * (1 - q) / nr)
    else:
        out["acc"] = out["acc_se"] = np.nan
    out["n"] = n
    return out


LEVEL_KEYS = {
    "cell": lambda d: [(round(float(t), 3), round(float(w), 3)) for t, w in zip(d["T"], d["W"])],
    "W": lambda d: [round(float(w), 3) for w in d["W"]],
    "T": lambda d: [round(float(t), 3) for t in d["T"]],
}


def units_of(d: dict, level: str) -> list:
    keys = LEVEL_KEYS[level](d)
    return sorted(set(keys), key=lambda k: (k if isinstance(k, tuple) else (k,)))


def mask_of(d: dict, level: str, key) -> np.ndarray:
    keys = np.array(LEVEL_KEYS[level](d))
    if isinstance(key, tuple):
        return np.array([tuple(k) == key for k in keys])
    return keys == key


def design_matrix(level: str, keys: list) -> np.ndarray:
    """各档的设计特征。cell 用 (logT, W) 张成；单档用一维设计变量。"""
    if level == "cell":
        T = np.array([k[0] for k in keys], float)
        W = np.array([k[1] for k in keys], float)
        f1 = np.log(T / np.median(T))
        f2 = (W - W.mean()) / 1000.0
        return np.column_stack([np.ones(T.size), f1, f2, f1 * f2, f1 ** 2])
    if level == "W":
        W = np.array(keys, float)
        return np.column_stack([np.ones(W.size), (W - W.mean()) / 1000.0])
    T = np.array(keys, float)
    l = np.log(T)
    return np.column_stack([np.ones(T.size), l, l ** 2])


MODEL_SIZES = {
    "cell": {"M0": 1, "M1": 3, "M2": 4, "M3": 5},
    "W":    {"M0": 1, "M1": 2},
    "T":    {"M0": 1, "M1": 2, "M2": 3},
}


def fit_predict(X: np.ndarray, y: np.ndarray, x_new: np.ndarray, k: int) -> float:
    if k == 1:
        return float(np.mean(y))
    beta, *_ = np.linalg.lstsq(X[:, :k], y, rcond=None)
    return float(x_new[:k] @ beta)


# ---------------------------------------------------------------- 统计
def binom_sf(k: int, n: int) -> float:
    if n == 0:
        return float("nan")
    return float(sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n)


def corr(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 4 or np.std(a[m]) == 0 or np.std(b[m]) == 0:
        return float("nan")
    return float(np.corrcoef(a[m], b[m])[0, 1])


def rmse(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = np.isfinite(a) & np.isfinite(b)
    return float(np.sqrt(np.mean((a[m] - b[m]) ** 2))) if m.any() else float("nan")


def noise_ceiling(obs: list, se: list) -> tuple[float, float]:
    """由解析 SE 反推信度上限：rel = 1 − mean(SE²)/Var(obs)。返回 (rel, r_max)。"""
    o = np.asarray(obs, float)
    s = np.asarray(se, float)
    m = np.isfinite(o) & np.isfinite(s)
    if m.sum() < 5:
        return np.nan, np.nan
    var = float(np.var(o[m], ddof=1))
    if var <= 0:
        return np.nan, np.nan
    rel = max(0.0, 1.0 - float(np.mean(s[m] ** 2)) / var)
    return rel, float(math.sqrt(rel))


# ---------------------------------------------------------------- 主流程
def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description="设计点留出预测（只打印）")
    ap.add_argument("--levels", default="cell,W,T")
    ap.add_argument("--targets", default="drt,dacc,omit,mrt,acc")
    ap.add_argument("--max-omit", type=float, default=None)
    ap.add_argument("--min-acc", type=float, default=None)
    ap.add_argument("--loso", action="store_true", help="额外跑留一被试（较慢）")
    args = ap.parse_args(argv)

    levels = [x.strip() for x in args.levels.split(",") if x.strip() in LEVEL_KEYS]
    targets = [x.strip() for x in args.targets.split(",") if x.strip() in TARGET_INFO]

    items = []
    for c in range(1, 5):
        for p in sorted((ND_ROOT / f"Condition {c}").glob(f"EXP_data_group{c}_*.csv"),
                        key=lambda q: int(q.stem.rsplit("_", 1)[1])):
            items.append(p)

    subs, dropped = [], []
    for p in items:
        d = load_subject(p)
        if d is None:
            continue
        om = 100.0 * float(d["omission"].mean())
        acc = 100.0 * float(d["correct"][d["responded"]].mean()) if d["responded"].any() else np.nan
        if args.max_omit is not None and om / 100.0 > args.max_omit:
            dropped.append(f"{d['cond']}-{d['subject']}(遗漏{om:.0f}%)")
            continue
        if args.min_acc is not None and np.isfinite(acc) and acc / 100.0 < args.min_acc:
            dropped.append(f"{d['cond']}-{d['subject']}(正确{acc:.0f}%)")
            continue
        subs.append(d)

    print(f"# 设计点留出预测（{datetime.now():%Y-%m-%d %H:%M}）")
    print(f"被试 {len(subs)} 人" + (f"；剔除 {len(dropped)} 人：{'、'.join(dropped)}" if dropped else "")
          + "；P 组间（0/8/32/120），T×W 被试内（4×3）")
    n_trial = sum(int(s["rt"].size) for s in subs)
    print(f"试次 {n_trial:,}（剔除抢按与刺激期内按键后）；每人 "
          f"{sorted({int(s['rt'].size) for s in subs})} 试次")

    # ---------- 一、噪声地板
    print("\n## 一、噪声地板（由解析标准误反推信度上限）")
    print("| 档 | 目标量 | 点数/人 | 中位 SE | 跨单元方差 | rel_est | r_max |")
    print("|---|---|---|---|---|---|---|")
    ceil = {}
    for level in levels:
        for t in targets:
            obs, ses = [], []
            for d in subs:
                for k in units_of(d, level):
                    r = targets_from_mask(d, mask_of(d, level, k))
                    if np.isfinite(r[t]):
                        obs.append(r[t])
                        ses.append(r[f"{t}_se"])
            rel, rmax = noise_ceiling(obs, ses)
            ceil[(level, t)] = rmax
            npts = len(units_of(subs[0], level))
            print(f"| {level} | {t}（{TARGET_INFO[t]}） | {npts} | "
                  f"{np.nanmedian(ses):.2f} | {np.nanvar(obs, ddof=1):.1f} | "
                  f"{(f'{rel:.3f}' if np.isfinite(rel) else '—')} | "
                  f"{(f'{rmax:.3f}' if np.isfinite(rmax) else '—')} |")

    # ---------- 二、留一设计点
    print("\n## 二、留一设计点（被试内）：用其余点拟合，预测被留的点")
    print("`r_win` = 被试内去均值后的相关（只看「设计面能否解释此人自己的跨点变化」）；"
          "汇总 r 会混入被试间水平差异，故不作主判据。")
    print("| 档 | 目标量 | 模型 | r_win | r_win/r_max | RMSE | 噪声 SE | 优于 M0 人数 | 符号检验 p | 汇总 r |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    summary = defaultdict(dict)
    for level in levels:
        sizes = MODEL_SIZES[level]
        for t in targets:
            preds = {m: [] for m in sizes}
            obss = {m: [] for m in sizes}
            per_subj = {m: {} for m in sizes}
            ses_all = []
            for d in subs:
                keys = units_of(d, level)
                if len(keys) < 3:
                    continue
                X = design_matrix(level, keys)
                vals, ses = [], []
                for k in keys:
                    r = targets_from_mask(d, mask_of(d, level, k))
                    vals.append(r[t])
                    ses.append(r[f"{t}_se"])
                vals = np.array(vals, float)
                ses = np.array(ses, float)
                if np.isfinite(vals).sum() < 3:
                    continue
                ses_all.extend([s for s, v in zip(ses, vals) if np.isfinite(v) and np.isfinite(s)])
                for i, k in enumerate(keys):
                    if not np.isfinite(vals[i]):
                        continue
                    tr = [j for j in range(len(keys)) if j != i and np.isfinite(vals[j])]
                    if len(tr) < max(2, sizes["M1"]):
                        continue
                    for m, kk in sizes.items():
                        p = fit_predict(X[tr], vals[tr], X[i], kk)
                        preds[m].append(p)
                        obss[m].append(vals[i])
                        per_subj[m].setdefault((d["cond"], d["subject"]), []).append((p, vals[i]))
            if not preds["M0"]:
                continue
            rmax = ceil.get((level, t), np.nan)
            for m in sizes:
                r = corr(preds[m], obss[m])
                e = rmse(preds[m], obss[m])
                win = n = 0
                for sid, pairs in per_subj[m].items():
                    if m == "M0" or sid not in per_subj["M0"]:
                        continue
                    e_m = float(np.sqrt(np.mean([(a - b) ** 2 for a, b in pairs])))
                    e_0 = float(np.sqrt(np.mean([(a - b) ** 2 for a, b in per_subj["M0"][sid]])))
                    n += 1
                    win += int(e_m < e_0)
                pv = binom_sf(win, n) if m != "M0" else float("nan")
                # 被试内去均值相关：只看「设计面能否解释此人自己的跨点变化」。
                # 注意 M0 不可算：留一均值 =（总和−被留点)/(n−1)，与被留点机械负相关，
                # r_win 会恒为 −1；这是留一法的假象，不是模型在反向预测。M0 只按 RMSE 比。
                pc, oc = [], []
                if m != "M0":
                    for _sid, pairs in per_subj[m].items():
                        p_ = np.array([a for a, _b in pairs], float)
                        o_ = np.array([b for _a, b in pairs], float)
                        if p_.size >= 3:
                            pc.extend(p_ - p_.mean())
                            oc.extend(o_ - o_.mean())
                r_win = corr(pc, oc) if m != "M0" else np.nan
                ratio_w = (r_win / rmax) if (np.isfinite(r_win) and np.isfinite(rmax)
                                            and rmax > 0.1) else np.nan
                print(f"| {level} | {t} | {m} | "
                      f"{(f'{r_win:+.3f}' if np.isfinite(r_win) else '—')} | "
                      f"{(f'{ratio_w:.2f}' if np.isfinite(ratio_w) else '—')} | {e:.2f} | "
                      f"{np.nanmedian(ses_all):.2f} | {win}/{n} | "
                      f"{(f'{pv:.4f}' if np.isfinite(pv) else '—')} | {r:+.3f} |")
                summary[(level, t)][m] = (r, e, ratio_w, r_win, win, n)
            print("| | | | | | | | | | |")

    # ---------- 三、跨被试（可选）
    if args.loso:
        print("\n## 三、留一被试：用其余人的单元均值预测此人该单元")
        print("| 档 | 目标量 | 预测 r | RMSE | 基线 RMSE | 优于基线人数 | 符号检验 p |")
        print("|---|---|---|---|---|---|---|")
        for level in levels:
            for t in targets:
                pr, ob, bpr, bob, win, n = [], [], [], [], 0, 0
                for i, d in enumerate(subs):
                    train = [x for j, x in enumerate(subs) if j != i]
                    keys = units_of(d, level)
                    gm = [r[t] for x in train for k in units_of(x, level)
                          for r in [targets_from_mask(x, mask_of(x, level, k))] if np.isfinite(r[t])]
                    if not gm:
                        continue
                    grand = float(np.mean(gm))
                    e1, e2 = [], []
                    for k in keys:
                        r = targets_from_mask(d, mask_of(d, level, k))
                        if not np.isfinite(r[t]):
                            continue
                        vals = [rr[t] for x in train for kk in [k]
                                for rr in [targets_from_mask(x, mask_of(x, level, kk))]
                                if np.isfinite(rr[t])]
                        if not vals:
                            continue
                        pred = float(np.mean(vals))
                        pr.append(pred); ob.append(r[t])
                        bpr.append(grand); bob.append(r[t])
                        e1.append((pred - r[t]) ** 2)
                        e2.append((grand - r[t]) ** 2)
                    if len(e1) >= 3:
                        n += 1
                        win += int(np.mean(e1) < np.mean(e2))
                if pr:
                    print(f"| {level} | {t} | {corr(pr, ob):+.3f} | {rmse(pr, ob):.2f} | "
                          f"{rmse(bpr, bob):.2f} | {win}/{n} | {binom_sf(win, n):.4f} |")

    # ---------- 四、按 P 分组（行为层看 H1）
    print("\n## 四、按 P 分组的描述（组间维度；H1 的行为层足迹）")
    print("| P | 人数 | ΔRT (ms) | ΔACC (pp) | 遗漏率 (%) | 已答正确率 (%) | 平均 RT (ms) |")
    print("|---|---|---|---|---|---|---|")
    for cond in (1, 2, 3, 4):
        grp = [s for s in subs if s["cond"] == cond]
        if not grp:
            continue
        vals = defaultdict(list)
        for d in grp:
            r = targets_from_mask(d, np.ones(d["rt"].size, bool))
            for t in ("drt", "dacc", "omit", "acc", "mrt"):
                if np.isfinite(r[t]):
                    vals[t].append(r[t])
        print(f"| {P_OF_COND[cond]} | {len(grp)} | {np.mean(vals['drt']):+.1f} | "
              f"{np.mean(vals['dacc']):+.2f} | {np.mean(vals['omit']):.1f} | "
              f"{np.mean(vals['acc']):.1f} | {np.mean(vals['mrt']):.0f} |")

    # ---------- 五、P 的组间趋势（探索）
    print("\n## 五、P 的组间趋势（探索；组间设计，每组 7–10 人）")
    print("预测变量用模型自己的饱和形状 f_P = 1 − exp(−P/30)；对**被试级**目标量做简单回归。"
          "P 在组间分配，不能排除个体差异，只能作趋势证据。")
    print("| 目标量 | 斜率 | SE | t | p（正态近似） | r | 方向 |")
    print("|---|---|---|---|---|---|---|")
    fp = {c: 1.0 - math.exp(-P_OF_COND[c] / 30.0) for c in (1, 2, 3, 4)}
    for t in ("drt", "dacc", "omit", "acc", "mrt"):
        xs, ys = [], []
        for d in subs:
            r = targets_from_mask(d, np.ones(d["rt"].size, bool))
            if np.isfinite(r[t]):
                xs.append(fp[d["cond"]])
                ys.append(r[t])
        x = np.asarray(xs, float)
        y = np.asarray(ys, float)
        if x.size < 6 or np.var(x) == 0:
            continue
        sxx = float(np.sum((x - x.mean()) ** 2))
        b = float(np.sum((x - x.mean()) * (y - y.mean())) / sxx)
        a = float(y.mean() - b * x.mean())
        resid = y - (a + b * x)
        s2 = float(np.sum(resid ** 2) / (x.size - 2))
        se = math.sqrt(s2 / sxx)
        tt = b / se if se > 0 else float("nan")
        pv = math.erfc(abs(tt) / math.sqrt(2)) if np.isfinite(tt) else float("nan")
        rr = float(np.corrcoef(x, y)[0, 1])
        direction = "随 P 上升" if b > 0 else "随 P 下降"
        print(f"| {t}（{TARGET_INFO[t]}） | {b:+.2f} | {se:.2f} | {tt:+.2f} | {pv:.4f} | "
              f"{rr:+.3f} | {direction} |")

    # ---------- 六、读法
    print("\n## 六、怎么读")
    print("- **r / r_max ≥ 0.5** 才算「设计参数真的带来可预测性」；r ≈ 0 而 r_max 高 = 设计面解释不了该目标。")
    print("- RMSE 与噪声 SE 同量级 ⇒ 预测误差已被测量噪声解释完，模型没留下可改进的空间。")
    print("- W 档两端（300 / 1800 ms）是**外推**：用 2 档线性拟合预测第 3 档，没有任何校核点。")
    print("- T 档是 log T 上的内插/端点外推；cell 档是最细颗粒度，但每格仅约 24 试次/身份，噪声最大。")
    print("- 三点局限必须一起报：(a) 单元内试次有限；(b) T 仅 4 档、W 仅 3 档，函数形式的自由度极小；"
          "(c) 全部留出都在被试自己的设计网格内，属设计面的外推，不是跨人群外推。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
