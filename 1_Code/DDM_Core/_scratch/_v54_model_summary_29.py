# -*- coding: utf-8 -*-
"""29 人 M-T3 组层参数汇总（表 8-2 / 表 8-5 的数据来源）。

读 `stage8_phase_a`（12 轮）与 `stage8_phase_a_mt3_continue`（追加至 108 轮），
把 x 空间 mu 换算回自然尺度，并用 delta 方法给出 SE。
输出：`2_Data/Real_Data/New_Design/_pipeline/v54_29/model_summary_29.json/.md`
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.special import expit

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO = Path(r"D:\GitHub_programe\GitHub\Guassion-Process-Experiment-Design")
sys.path[:0] = [str(REPO / "1_Code" / "DDM_Core")]

from mapping import PARAM_BOUNDS, WITHIN_FREE_LIN  # noqa: E402

PIPE = REPO / "2_Data" / "Real_Data" / "New_Design" / "_pipeline"
CONT = PIPE / "stage8_phase_a_mt3_continue" / "continuation_results.json"
OUT = PIPE / "v54_29"
NAMES = list(WITHIN_FREE_LIN)


def to_nat(name: str, x: float) -> float:
    lo, hi = PARAM_BOUNDS[name]
    return lo + (hi - lo) * expit(x)


def se_nat(name: str, x: float, se_x: float) -> float:
    lo, hi = PARAM_BOUNDS[name]
    s = expit(x)
    return float((hi - lo) * s * (1 - s) * se_x)


def main() -> None:
    res = json.loads(CONT.read_text(encoding="utf-8"))
    out = {"source": str(CONT), "names": NAMES, "groups": {}}
    for g, gr in res["groups"].items():
        fit, hyp = gr["fit"], gr["hyper"]
        mu = np.asarray(fit["mu"], dtype=float)
        cov = np.asarray(hyp["cov"], dtype=float)
        n = len(mu)
        se_x = np.sqrt(np.clip(np.diag(cov)[:n], 0, None))
        nat = {nm: to_nat(nm, mu[i]) for i, nm in enumerate(NAMES)}
        se = {nm: se_nat(nm, mu[i], se_x[i]) for i, nm in enumerate(NAMES)}
        lik = gr.get("hyper_likelihood_only") or {}
        out["groups"][g] = {
            "n_subjects": gr["n_subjects"],
            "k": gr["k"],
            "n_em_total": fit.get("n_em_used_total"),
            "step_last": (fit.get("history") or [{}])[-1].get("step")
            if isinstance(fit.get("history"), list) and fit["history"]
            and isinstance(fit["history"][-1], dict) else None,
            "converged": gr.get("converged"),
            "n_flipped": fit.get("n_flipped"),
            "min_eig": float(np.min(hyp["eigval"])),
            "min_eig_lik_only": (float(np.min(lik["eigval"]))
                                 if lik.get("eigval") is not None else None),
            "log_joint_total": fit.get("log_joint_total"),
            "mu_nat": nat,
            "se_nat": se,
            "mu_x": dict(zip(NAMES, mu.tolist())),
            "se_x": dict(zip(NAMES, se_x.tolist())),
            "cov_shape": list(cov.shape),
            "hist_last": (fit["history"][-1] if isinstance(fit.get("history"), list)
                          and fit["history"] else None),
        }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "model_summary_29.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")

    lines = ["# 29 人 M-T3 组层参数（x→自然尺度，SE 用 delta 方法）", ""]
    for nm in ["beta_S", "dz_S", "t0", "d_ref", "beta_T", "beta_ST", "a_ref", "delta_a"]:
        row = " | ".join(
            f"{out['groups'][g]['mu_nat'][nm]:+.3f} ({out['groups'][g]['se_nat'][nm]:.3f})"
            for g in sorted(out["groups"]))
        lines.append(f"- {nm}: {row}")
    lines += ["", "| 组 | n | 总EM | last step | converged | n_flipped | min eig | lik-only min eig |",
              "|---|---:|---:|---:|---|---:|---:|---:|"]
    for g in sorted(out["groups"]):
        d = out["groups"][g]
        step = d.get("hist_last") or {}
        step = step.get("step")
        lines.append(f"| {g} | {d['n_subjects']} | {d['n_em_total']} | {step} | "
                     f"{d['converged']} | {d['n_flipped']} | {d['min_eig']:.5f} | "
                     f"{d['min_eig_lik_only']} |")
    (OUT / "model_summary_29.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
