# -*- coding: utf-8 -*-
"""29 人行为层补充统计（表 8-1 / §8.3.1 / §8.3.4 所需）：
分位差、重叠系数、符号检验、2×2 重复测量方差分析（RT 与 ACC）、命中/虚报率。
输出 `v54_29/behav_extra_29.json/.md`。
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO = Path(r"D:\GitHub_programe\GitHub\Guassion-Process-Experiment-Design")
sys.path[:0] = [str(REPO / "1_Code" / "DDM_Core"),
                str(REPO / "1_Code" / "Experiment")]

import stage8_run as S              # noqa: E402
from mapping import MappingParams   # noqa: E402

PARTS = REPO / "2_Data" / "Real_Data" / "New_Design" / "_pipeline" / "stage8_phase_a" / "participants.json"
OUT = REPO / "2_Data" / "Real_Data" / "New_Design" / "_pipeline" / "v54_29"
QS = np.array([10, 25, 50, 75, 90])

paths = [Path(p["path"]) for p in json.loads(PARTS.read_text(encoding="utf-8"))]
people, _ = S.collect(paths, None, MappingParams(shape_model="lin"))

rt_all, self_all, corr_all, p_all = [], [], [], []
per_diff, subj = [], []
cell_rt = {k: [] for k in ("sm", "sn", "om", "on")}
cell_acc = {k: [] for k in ("sm", "sn", "om", "on")}
hits, fas = [], []
for p in people:
    tr = p["tr"]
    o = np.asarray(tr["omission"]) == 0
    rt = np.asarray(tr["rt"])[o]
    sf = np.asarray(tr["is_self"])[o] == 1
    mt = np.asarray(tr["is_match"])[o] == 1
    side = np.asarray(tr["side"])[o]
    corr = (side == 1) == mt
    rt_all.append(rt); self_all.append(sf)
    corr_all.append(corr); p_all.append(np.asarray(tr["P"])[o])
    per_diff.append((np.median(rt[~sf]) - np.median(rt[sf])) * 1000)
    for k, m in (("sm", sf & mt), ("sn", sf & ~mt), ("om", ~sf & mt), ("on", ~sf & ~mt)):
        cell_rt[k].append(float(np.median(rt[m])) * 1000)
        cell_acc[k].append(float(corr[m].mean()))
    hits.append(float((side[mt] == 1).mean()))
    fas.append(float((side[~mt] == 1).mean()))

rt = np.concatenate(rt_all); sm = np.concatenate(self_all)
q_self = np.percentile(rt[sm], QS) * 1000
q_other = np.percentile(rt[~sm], QS) * 1000
qdiff = q_other - q_self

sd_within = float(np.mean([np.std(r, ddof=1) for r in rt_all])) * 1000
ov = float(2 * stats.norm.cdf(
    -abs(np.median(rt[~sm]) - np.median(rt[sm])) * 1000 / (2 * sd_within)))

per = np.asarray(per_diff)
n_pos = int((per > 0).sum())
p_sign = float(stats.binomtest(n_pos, per.size, 0.5).pvalue)


def rm_anova(d: dict) -> dict:
    """2(身份) × 2(匹配) 被试内方差分析，返回三个 F 与 p（误差项 = 对应交互×被试）。"""
    a = np.asarray(d["sm"]); b = np.asarray(d["sn"])
    c = np.asarray(d["om"]); e = np.asarray(d["on"])
    n = a.size
    Y = np.stack([a, b, c, e], axis=1)           # [i, (sm, sn, om, on)]
    gm = Y.mean()
    mi = Y.mean(axis=1)                           # 被试均值
    y_self = Y[:, :2].mean(axis=1)                # 自我行（跨匹配）
    y_oth = Y[:, 2:].mean(axis=1)
    y_match = Y[:, [0, 2]].mean(axis=1)           # 匹配列（跨身份）
    y_non = Y[:, [1, 3]].mean(axis=1)

    ss_a = n * 2 * ((y_self.mean() - gm) ** 2 + (y_oth.mean() - gm) ** 2)
    ss_b = n * 2 * ((y_match.mean() - gm) ** 2 + (y_non.mean() - gm) ** 2)
    cell = Y.mean(axis=0)
    ss_ab = n * sum((cell[k] - (y_self.mean() if k < 2 else y_oth.mean())
                     - (y_match.mean() if k in (0, 2) else y_non.mean()) + gm) ** 2
                    for k in range(4))
    err_a = float(2 * (((y_self - mi) ** 2 + (y_oth - mi) ** 2)).sum())
    err_b = float(2 * (((y_match - mi) ** 2 + (y_non - mi) ** 2)).sum())
    ss_tot_within = float(((Y - mi[:, None]) ** 2).sum())
    err_ab = ss_tot_within - err_a - err_b - ss_ab
    df = n - 1
    out = {}
    for name, ss, err in (("identity", ss_a, err_a), ("match", ss_b, err_b),
                          ("interaction", ss_ab, err_ab)):
        F = float((ss / 1) / (err / df))
        out[name] = {"F": F, "p": float(stats.f.sf(F, 1, df))}
    return out


anova_rt = rm_anova(cell_rt)
anova_acc = rm_anova(cell_acc)

res = {
    "n_subjects": len(people),
    "n_trials": int(rt.size),
    "quantiles_self_ms": dict(zip([f"p{q}" for q in QS], q_self.round(1).tolist())),
    "quantiles_other_ms": dict(zip([f"p{q}" for q in QS], q_other.round(1).tolist())),
    "quantile_diff_ms": dict(zip([f"p{q}" for q in QS], qdiff.round(1).tolist())),
    "within_sd_ms": round(sd_within, 1),
    "overlap": round(ov, 4),
    "subject_level_delta_rt_median_mean": float(per.mean()),
    "subject_level_delta_rt_median_sd": float(per.std(ddof=1)),
    "n_positive_subject_delta": n_pos,
    "sign_test_p": p_sign,
    "cell_rt_median_mean": {k: float(np.mean(v)) for k, v in cell_rt.items()},
    "cell_acc_mean": {k: float(np.mean(v)) for k, v in cell_acc.items()},
    "anova_rt": anova_rt,
    "anova_acc": anova_acc,
    "hit_self": float(np.mean(hits)),
    "fa_self": float(np.mean(fas)),
    "hit_other": float(np.mean(hits)),
    "fa_other": float(np.mean(fas)),
}
# 命中/虚报按身份拆分需要逐身份统计，这里单独重算
h_s, f_s, h_o, f_o = [], [], [], []
for p in people:
    tr = p["tr"]
    o = np.asarray(tr["omission"]) == 0
    sf = np.asarray(tr["is_self"])[o] == 1
    mt = np.asarray(tr["is_match"])[o] == 1
    side = np.asarray(tr["side"])[o]
    h_s.append(float((side[sf & mt] == 1).mean()))
    f_s.append(float((side[sf & ~mt] == 1).mean()))
    h_o.append(float((side[~sf & mt] == 1).mean()))
    f_o.append(float((side[~sf & ~mt] == 1).mean()))
res["hit_self"] = float(np.mean(h_s)); res["fa_self"] = float(np.mean(f_s))
res["hit_other"] = float(np.mean(h_o)); res["fa_other"] = float(np.mean(f_o))

# 快反应带（RT ≤ 400 ms）占比与其正确率
corr_cat = np.concatenate(corr_all)
Pv_all = np.concatenate(p_all)
fast = rt <= 0.400
res["fast_share"] = float(fast.mean())
res["fast_acc"] = float(corr_cat[fast].mean())
res["slow_acc"] = float(corr_cat[~fast].mean())

# 按练习量分组的池化 ΔRT 中位与 ΔACC（供图 8-1D 与正文）
group_stats = {}
for pv in sorted(set(int(x) for x in Pv_all)):
    m = Pv_all == pv
    group_stats[str(pv)] = {
        "n_trials": int(m.sum()),
        "dRT_pooled_median": float((np.median(rt[~sm & m]) - np.median(rt[sm & m])) * 1000),
        "dACC_pooled": float(corr_cat[sm & m].mean() - corr_cat[~sm & m].mean()),
    }
res["group_stats"] = group_stats

# 被试级总体 ΔACC（供 §8.3.1 与基准定位）
d_acc_subj = []
for p in people:
    tr = p["tr"]
    o = np.asarray(tr["omission"]) == 0
    sf = np.asarray(tr["is_self"])[o] == 1
    corr_p = (np.asarray(tr["side"])[o] == 1) == (np.asarray(tr["is_match"])[o] == 1)
    d_acc_subj.append(float(corr_p[sf].mean() - corr_p[~sf].mean()))
d_acc_subj = np.asarray(d_acc_subj)
res["subject_delta_acc_mean"] = float(d_acc_subj.mean())
res["subject_delta_acc_sd"] = float(d_acc_subj.std(ddof=1))
res["subject_delta_acc_t"] = float(stats.ttest_1samp(d_acc_subj, 0).statistic)
res["subject_delta_acc_p"] = float(stats.ttest_1samp(d_acc_subj, 0).pvalue)
res["subject_delta_acc_positive"] = int((d_acc_subj > 0).sum())
res["subject_delta_rt_mean"] = float(per.mean())
res["subject_delta_rt_sd"] = float(per.std(ddof=1))
res["subject_delta_rt_t"] = float(stats.ttest_1samp(per, 0).statistic)
res["subject_delta_rt_p"] = float(stats.ttest_1samp(per, 0).pvalue)

# 基准百分位（与文献同口径：被试级均值）
import pandas as pd
bench = pd.read_csv(REPO / "2_Data/Real_Data/_spe_baseline/spe_level_summary_all.csv",
                    encoding="utf-8-sig")
lit = bench[(bench.source == "lit") & (bench.other_identity == "Stranger")].dropna(
    subset=["dRT_mean", "dACC_mean"])
res["benchmark"] = {
    "n_lit": int(len(lit)),
    "dRT_subject_mean": float(per.mean()),
    "dACC_subject_mean": float(d_acc_subj.mean()),
    "p_rt": float(stats.percentileofscore(lit["dRT_mean"], per.mean(), kind="mean")),
    "p_acc": float(stats.percentileofscore(lit["dACC_mean"], d_acc_subj.mean(), kind="mean")),
    "lit_median_dRT": float(lit["dRT_mean"].median()),
    "lit_median_dACC": float(lit["dACC_mean"].median()),
}

(OUT / "behav_extra_29.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                         encoding="utf-8")

lines = ["# 29 人行为层补充统计（v5.4）", "",
         f"- 分位差（他人−自我，ms）：p10 {qdiff[0]:+.1f}、p25 {qdiff[1]:+.1f}、"
         f"p50 {qdiff[2]:+.1f}、p75 {qdiff[3]:+.1f}、p90 {qdiff[4]:+.1f}",
         f"- 自我分位：p10 {q_self[0]:.0f}、p50 {q_self[2]:.0f}、p90 {q_self[4]:.0f} ms；"
         f"他人：p10 {q_other[0]:.0f}、p50 {q_other[2]:.0f}、p90 {q_other[4]:.0f} ms",
         f"- 个体内 RT SD 均值 {sd_within:.0f} ms；边缘分布重叠系数 {ov:.3f}",
         f"- 被试级 Δ 中位（他人−自我）：均值 {per.mean():+.1f} ms、SD {per.std(ddof=1):.1f}；"
         f"{n_pos}/{per.size} 为正；符号检验 p = {p_sign:.2e}",
         f"- 2×2 单元格 RT 中位（被试均值）：自我匹配 {np.mean(cell_rt['sm']):.0f}、自我非匹配 "
         f"{np.mean(cell_rt['sn']):.0f}、他人匹配 {np.mean(cell_rt['om']):.0f}、他人非匹配 "
         f"{np.mean(cell_rt['on']):.0f} ms",
         f"- 2×2 ANOVA（RT）：身份 F = {anova_rt['identity']['F']:.2f}（p = {anova_rt['identity']['p']:.4f}）、"
         f"匹配 F = {anova_rt['match']['F']:.2f}（p = {anova_rt['match']['p']:.4f}）、"
         f"交互 F = {anova_rt['interaction']['F']:.2f}（p = {anova_rt['interaction']['p']:.4f}）",
         f"- 2×2 ANOVA（ACC）：身份 F = {anova_acc['identity']['F']:.2f}（p = {anova_acc['identity']['p']:.4f}）、"
         f"匹配 F = {anova_acc['match']['F']:.2f}（p = {anova_acc['match']['p']:.4f}）、"
         f"交互 F = {anova_acc['interaction']['F']:.2f}（p = {anova_acc['interaction']['p']:.4f}）",
         f"- 命中率 自我 {np.mean(h_s):.3f}、他人 {np.mean(h_o):.3f}；虚报率 自我 {np.mean(f_s):.3f}、"
         f"他人 {np.mean(f_o):.3f}",
         f"- 快反应带（RT ≤ 400 ms）占 {res['fast_share'] * 100:.1f}%，其正确率 {res['fast_acc']:.3f}；"
         f"其余试次 {res['slow_acc']:.3f}",
         f"- 被试级总体 ΔACC（自我−他人）：{res['subject_delta_acc_mean'] * 100:+.2f} 个百分点"
         f"（SD {res['subject_delta_acc_sd'] * 100:.2f}），t = {res['subject_delta_acc_t']:.2f}，"
         f"p = {res['subject_delta_acc_p']:.2e}，{res['subject_delta_acc_positive']}/29 为正",
         f"- 被试级总体 ΔRT（中位差）：{res['subject_delta_rt_mean']:+.1f} ms（SD "
         f"{res['subject_delta_rt_sd']:.1f}），t = {res['subject_delta_rt_t']:.2f}，p = "
         f"{res['subject_delta_rt_p']:.2e}",
         f"- 练习量分组（池化）：" + "；".join(
             f"P={k}: ΔRT {v['dRT_pooled_median']:+.0f} ms、ΔACC {v['dACC_pooled']:+.3f}"
             for k, v in group_stats.items()),
         f"- 基准百分位（被试级）：n_lit={res['benchmark']['n_lit']}，"
         f"ΔRT {res['benchmark']['dRT_subject_mean']:+.1f} ms → P{res['benchmark']['p_rt']:.1f}；"
         f"ΔACC {res['benchmark']['dACC_subject_mean']:+.4f} → P{res['benchmark']['p_acc']:.1f}"]
(OUT / "behav_extra_29.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
