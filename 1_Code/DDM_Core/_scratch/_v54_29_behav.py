# -*- coding: utf-8 -*-
"""v5.4 · 29 人主分析的行为层重算（只读原始数据）。

产物：
  2_Data/Real_Data/New_Design/_pipeline/v54_29/spe_interaction_29.json
  2_Data/Real_Data/New_Design/_pipeline/v54_29/behavior_summary_29.json
  2_Data/Real_Data/New_Design/_pipeline/v54_29/behavior_summary_29.md

口径：
  - 29 人 = stage8_phase_a/participants.json 的 N_main（8/6/8/7）
  - 只用 formal 试次；omission 不进入 RT/ACC 分母（ACC 的分母是已反应试次）
  - RT 为被试内单元中位；Δ = 他人 − 自我（RT）/ 自我 − 他人（ACC）
  - SDT 用 log-linear 校正（hit/FA 各 +0.5，分母 +1）
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

REPO = Path(r"D:\GitHub_programe\GitHub\Guassion-Process-Experiment-Design")
sys.path[:0] = [str(REPO / "1_Code" / "DDM_Core"),
                str(REPO / "1_Code" / "Experiment")]

import stage8_run as S  # noqa: E402
from mapping import MappingParams  # noqa: E402

PARTS = REPO / "2_Data/Real_Data/New_Design/_pipeline/stage8_phase_a/participants.json"
OUT = REPO / "2_Data/Real_Data/New_Design/_pipeline/v54_29"
OUT.mkdir(parents=True, exist_ok=True)


def sdt(hits, n_sig, fa, n_noise):
    h = (hits + 0.5) / (n_sig + 1.0)
    f = (fa + 0.5) / (n_noise + 1.0)
    zh, zf = stats.norm.ppf(h), stats.norm.ppf(f)
    return float(zh - zf), float(-0.5 * (zh + zf))


def rep(name, x, unit="ms"):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    t, p = stats.ttest_1samp(x, 0.0)
    dz = x.mean() / x.std(ddof=1)
    w = stats.wilcoxon(x).pvalue if np.any(x != 0) else 1.0
    out = {
        "name": name, "unit": unit, "n": int(len(x)),
        "mean": float(x.mean()), "sd": float(x.std(ddof=1)),
        "sem": float(x.std(ddof=1) / np.sqrt(len(x))),
        "dz": float(dz), "t": float(t), "p": float(p), "p_wilcoxon": float(w),
        "positive": int((x > 0).sum()),
    }
    print(f"{name:<28} {out['mean']:+8.3f} ± {out['sem']:.3f}  "
          f"dz={dz:+.2f} t={t:+.2f} p={p:.4g}  {out['positive']}/{len(x)} 为正")
    return out


def main():
    parts = json.loads(PARTS.read_text(encoding="utf-8"))
    paths = [Path(p["path"]) for p in parts]
    people, rejected = S.collect(paths, None, MappingParams(shape_model="lin"))
    print(f"读入 {len(people)} 人，拒绝 {len(rejected)} 人")
    if rejected:
        print("拒绝：", rejected)

    rows = []
    for p in people:
        tr = p["tr"]
        om = np.asarray(tr["omission"]) == 0
        side = np.asarray(tr["side"])[om]
        match = np.asarray(tr["is_match"])[om] == 1
        rt = np.asarray(tr["rt"])[om]
        self_ = np.asarray(tr["is_self"])[om] == 1
        resp_match = side == 1
        corr = resp_match == match

        rec = {"sid": p.get("sid", "?"), "group": int(p.get("group", 0))}
        for name, m in (("sm", self_ & match), ("sn", self_ & ~match),
                        ("om", ~self_ & match), ("on", ~self_ & ~match)):
            rec[name + "_n"] = int(m.sum())
            rec[name + "_rt"] = float(np.median(rt[m])) if m.any() else np.nan
            rec[name + "_acc"] = float(corr[m].mean()) if m.any() else np.nan
        for tag, sel in (("self", self_), ("other", ~self_)):
            hit = int((resp_match[sel & match]).sum())
            n_sig = int((sel & match).sum())
            fa = int((resp_match[sel & ~match]).sum())
            n_noise = int((sel & ~match).sum())
            rec[tag + "_d"], rec[tag + "_c"] = sdt(hit, n_sig, fa, n_noise)
            rec[tag + "_hit"] = hit / max(n_sig, 1)
            rec[tag + "_fa"] = fa / max(n_noise, 1)
        rows.append(rec)

    (OUT / "spe_interaction_29.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")

    def col(k):
        return np.array([r[k] for r in rows], float)

    print("\n一、2×2 单元中位 RT / 正确率（被试内中位，再对 29 人取中位）")
    cells = {}
    for name, lab in (("sm", "自我×匹配"), ("sn", "自我×非匹配"),
                      ("om", "他人×匹配"), ("on", "他人×非匹配")):
        cells[name] = {
            "label": lab,
            "n_mean": float(col(name + "_n").mean()),
            "rt_median": float(np.nanmedian(col(name + "_rt")) * 1000),
            "acc_median": float(np.nanmedian(col(name + "_acc"))),
        }
        print(f"  {lab:<10} n/人={cells[name]['n_mean']:.0f} "
              f"RT={cells[name]['rt_median']:.0f} ms  ACC={cells[name]['acc_median']:.3f}")

    d_rt_m = (col("sm_rt") - col("om_rt")) * 1000.0
    d_rt_n = (col("sn_rt") - col("on_rt")) * 1000.0
    d_ac_m = col("sm_acc") - col("om_acc")
    d_ac_n = col("sn_acc") - col("on_acc")

    print("\n二、逐被试效应")
    effects = [
        rep("ΔRT 匹配（他人−自我）", d_rt_m),
        rep("ΔRT 非匹配（他人−自我）", d_rt_n),
        rep("ΔACC 匹配（自我−他人）", d_ac_m * 100, "百分点"),
        rep("ΔACC 非匹配（自我−他人）", d_ac_n * 100, "百分点"),
        rep("交互：ΔRT（匹配−非匹配）", d_rt_m - d_rt_n),
        rep("交互：ΔACC（匹配−非匹配）", (d_ac_m - d_ac_n) * 100, "百分点"),
    ]

    dd = col("self_d") - col("other_d")
    dc = col("self_c") - col("other_c")
    print("\n三、SDT")
    sdt_effects = [rep("Δd′（自我−他人）", dd, "d′"), rep("Δc（自我−他人）", dc, "c")]

    # 总体描述（合并试次，按已反应）
    all_rt, all_self, all_corr = [], [], []
    for p in people:
        tr = p["tr"]
        om = np.asarray(tr["omission"]) == 0
        all_rt.append(np.asarray(tr["rt"])[om])
        all_self.append(np.asarray(tr["is_self"])[om] == 1)
        all_corr.append((np.asarray(tr["side"])[om] == 1) == (np.asarray(tr["is_match"])[om] == 1))
    rt = np.concatenate(all_rt); sm = np.concatenate(all_self); corr = np.concatenate(all_corr)
    overall = {
        "n_subjects": len(people),
        "n_responded": int(len(rt)),
        "acc": float(corr.mean()),
        "rt_median_ms": float(np.median(rt) * 1000),
        "acc_self": float(corr[sm].mean()),
        "acc_other": float(corr[~sm].mean()),
        "rt_self_median_ms": float(np.median(rt[sm]) * 1000),
        "rt_other_median_ms": float(np.median(rt[~sm]) * 1000),
    }
    print("\n四、总体")
    print(overall)

    # 基准百分位（lit Stranger 数据集级分布）
    bench = pd.read_csv(REPO / "2_Data/Real_Data/_spe_baseline/spe_level_summary_all.csv",
                        encoding="utf-8-sig")
    lit = bench[(bench.source == "lit") & (bench.other_identity == "Stranger")].dropna(
        subset=["dRT_mean", "dACC_mean"])
    p_rt = float(stats.percentileofscore(lit["dRT_mean"], overall["rt_other_median_ms"] - overall["rt_self_median_ms"], kind="mean"))
    p_acc = float(stats.percentileofscore(lit["dACC_mean"], overall["acc_self"] - overall["acc_other"], kind="mean"))
    bench_out = {"n_lit": int(len(lit)), "p_rt": p_rt, "p_acc": p_acc,
                 "dRT": overall["rt_other_median_ms"] - overall["rt_self_median_ms"],
                 "dACC": overall["acc_self"] - overall["acc_other"]}
    print("五、基准百分位：", bench_out)

    summary = {
        "source": "29-person N_main (8/6/8/7)",
        "participants": str(PARTS),
        "cells": cells, "effects": effects, "sdt": sdt_effects,
        "overall": overall, "benchmark": bench_out,
    }
    (OUT / "behavior_summary_29.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")

    lines = ["# 29 人主分析行为层重算（v5.4）", "",
             f"- 被试：{overall['n_subjects']}（8/6/8/7）",
             f"- 已反应试次：{overall['n_responded']}",
             f"- 总正确率：{overall['acc']:.4f}",
             f"- RT 中位：{overall['rt_median_ms']:.1f} ms",
             f"- 自我 ACC：{overall['acc_self']:.4f}；他人 ACC：{overall['acc_other']:.4f}",
             f"- 自我 RT 中位：{overall['rt_self_median_ms']:.1f} ms；他人：{overall['rt_other_median_ms']:.1f} ms",
             f"- 基准百分位：RT P={p_rt:.1f}，ACC P={p_acc:.1f}（n_lit={len(lit)}）", "",
             "## 效应", ""]
    for e in effects + sdt_effects:
        lines.append(f"- {e['name']}：{e['mean']:+.3f} ± {e['sem']:.3f} {e['unit']}，"
                     f"dz={e['dz']:+.2f}，t={e['t']:+.2f}，p={e['p']:.4g}，"
                     f"{e['positive']}/{e['n']} 为正")
    (OUT / "behavior_summary_29.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("saved:", OUT)


if __name__ == "__main__":
    main()
