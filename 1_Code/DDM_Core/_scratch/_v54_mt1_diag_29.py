# -*- coding: utf-8 -*-
"""29 人 M-T1 诊断汇总（表 8-2 的不可识别性证据）。

phase A 只跑了 12 轮 EM 的 M-T1（fit_only），不重跑，只读取诊断量：
超参 Hessian 的特征值、rho 的被试级众数（x→[0,3] 自然尺度）。
输出：`v54_29/mt1_diag_29.json/.md`
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.special import expit

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO = Path(r"D:\GitHub_programe\GitHub\Guassion-Process-Experiment-Design")
PIPE = REPO / "2_Data" / "Real_Data" / "New_Design" / "_pipeline"
OUT = PIPE / "v54_29"
RHO_BOUNDS = (0.0, 3.0)

rows = {}
for g in (1, 2, 3, 4):
    f = PIPE / "stage8_phase_a" / "tasks" / f"g{g}_M-T1" / "stage8_results.json"
    if not f.exists():
        rows[g] = {"missing": str(f)}
        continue
    d = json.loads(f.read_text(encoding="utf-8"))
    r = d["groups"][str(g)]["M-T1"]
    eig = np.asarray(r["hyper"]["eigval"], dtype=float)
    modes = np.asarray(r["fit"]["modes"], dtype=float)
    # 最后 8 个是 within 参数，第 9 个是 rho
    x_rho = modes[:, -1] if modes.shape[1] == 9 else modes[:, 8]
    rho = RHO_BOUNDS[0] + (RHO_BOUNDS[1] - RHO_BOUNDS[0]) * expit(x_rho)
    rows[g] = {
        "n_subjects": r["n_subjects"],
        "k": r["k"],
        "n_flipped": r["fit"].get("n_flipped"),
        "n_em_used": r["fit"].get("n_em_used"),
        "min_eig": float(eig.min()),
        "n_neg_eig": int((eig < 0).sum()),
        "rho_modes": rho.tolist(),
        "rho_median": float(np.median(rho)),
        "rho_gt_2_65": int((rho > 2.65).sum()),
    }

all_rho = [v for g in rows for v in rows[g].get("rho_modes", [])]
summary = {
    "groups": rows,
    "n_rho_total": len(all_rho),
    "n_rho_gt_2_65": int(sum(1 for v in all_rho if v > 2.65)),
    "n_groups_min_eig_positive": int(sum(1 for g in rows if rows[g].get("min_eig", -1) > 0)),
}
(OUT / "mt1_diag_29.json").write_text(
    json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")

lines = ["# 29 人 M-T1 可识别性诊断（phase A，12 轮 EM）", ""]
lines.append("| 组 | n | 最小特征值 | 负特征值个数 | n_flipped | rho 中位 | rho > 2.65 |")
lines.append("|---|---:|---:|---:|---:|---:|---:|")
for g in rows:
    d = rows[g]
    if "missing" in d:
        lines.append(f"| {g} | — | 缺失 | — | — | — | — |")
        continue
    lines.append(f"| {g} | {d['n_subjects']} | {d['min_eig']:.4f} | {d['n_neg_eig']} | "
                 f"{d['n_flipped']} | {d['rho_median']:.3f} | {d['rho_gt_2_65']}/{d['n_subjects']} |")
lines.append("")
lines.append(f"合计：rho 众数 > 2.65 的被试 {summary['n_rho_gt_2_65']}/{summary['n_rho_total']}；"
             f"最小特征值为正的组 {summary['n_groups_min_eig_positive']}/4。")
(OUT / "mt1_diag_29.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
