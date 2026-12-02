# -*- coding: utf-8 -*-
"""Read-only audit of the completed Stage 8 Phase A 29-person fit-only run."""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
DDM = ROOT / "1_Code" / "DDM_Core"
sys.path.insert(0, str(DDM))

import hier  # noqa: E402

DEFAULT_OUT = ROOT / "2_Data" / "Real_Data" / "New_Design" / "_pipeline" / "stage8_phase_a"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def core_equal(a: dict, b: dict) -> bool:
    return all(a.get(k) == b.get(k) for k in ("fit", "hyper", "seconds"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = ap.parse_args(argv)
    out = args.out_dir.resolve()
    status = load_json(out / "status.json")
    phase = load_json(out / "phase_a_results.json")
    people = load_json(out / "participants.json")

    errors: list[str] = []
    if status.get("state") != "done" or status.get("tasks_done") != 8:
        errors.append(f"任务状态不是 8/8 done：{status.get('state')} "
                      f"{status.get('tasks_done')}/{status.get('tasks_total')}")
    if any(int(t.get("returncode", -1)) != 0 for t in status.get("tasks") or []):
        errors.append("存在非零 returncode")
    if len(people) != 29:
        errors.append(f"participants 不是 29：{len(people)}")
    counts = Counter(int(p["group"]) for p in people)
    if counts != Counter({1: 8, 2: 6, 3: 8, 4: 7}):
        errors.append(f"分组人数不符：{dict(counts)}")
    if phase.get("participants") != people:
        errors.append("phase_a_results.participants 与 participants.json 不一致")

    expected_cfg = {
        "fit_only": True, "hyper_method": "analytic", "n_draws": 50,
        "n_em": 12, "n_ppc": 0, "n_x": 81,
        "p_between_neutral": True, "seed": 0,
    }
    if phase.get("config") != expected_cfg:
        errors.append(f"最终 config 不符：{phase.get('config')}")

    rows = []
    for gf in sorted((out / "tasks").glob("g*/stage8_group_*.json")):
        task = gf.parent.name
        group = str(int(gf.stem.rsplit("_", 1)[-1]))
        obj = load_json(gf)
        model = obj["config"]["models"][0]
        result = obj["results"][model]
        checkpoint = load_json(gf.parent / f"stage8_model_g{group}_{model}.json")["result"]
        runtime = load_json(gf.parent / "stage8_results.json")["groups"][group][model]
        final = phase["groups"][group][model]
        if not core_equal(result, checkpoint):
            errors.append(f"{task}: group 与 model checkpoint 核心字段不一致")
        if not core_equal(result, runtime):
            errors.append(f"{task}: group 与 stage8_results 核心字段不一致")
        if not core_equal(result, final):
            errors.append(f"{task}: group 与 phase_a_results 核心字段不一致")
        if result.get("loo") is not None or result.get("fit_only") is not True:
            errors.append(f"{task}: 不是纯 fit-only 结果")
        if "ppc" in result:
            errors.append(f"{task}: 不应存在 PPC")

        fit = result["fit"]
        hyper = result["hyper"]
        eig_prior = np.asarray(hyper["eigval"], dtype=float)
        lik_only = hier.hyper_hessian_analytic(
            fit["modes"], fit["covs"], fit["mu"], fit["log_sigma"],
            with_prior=False,
        )
        eig_lik = np.linalg.eigvalsh(-0.5 * (lik_only["H"] + lik_only["H"].T))
        last_step = float(fit["history"][-1]["step"])
        rho_summary = ""
        if model == "M-T1":
            k = int(result["k"])
            theta = np.asarray(hyper["theta0"], dtype=float)
            cov = np.asarray(hyper["cov"], dtype=float)
            x = float(theta[k - 1])
            u = 1.0 / (1.0 + math.exp(-x))
            rho = 3.0 * u
            rho_se = 3.0 * u * (1.0 - u) * math.sqrt(max(0.0, float(cov[k - 1, k - 1])))
            modes = np.asarray(fit["modes"], dtype=float)[:, k - 1]
            subject_rho = 3.0 / (1.0 + np.exp(-modes))
            rho_summary = (f"rho={rho:.3f}±{rho_se:.3f}; "
                           f"subj>2.65={int(np.sum(subject_rho > 2.65))}/{len(subject_rho)}")
        rows.append({
            "task": task, "model": model, "em": fit["n_em_used"],
            "last_step": last_step, "converged": last_step < 1e-4,
            "eig_prior_min": float(eig_prior.min()),
            "eig_lik_min": float(eig_lik.min()),
            "n_flipped_prior": int(np.sum(eig_prior <= 0)),
            "n_flipped_lik": int(np.sum(eig_lik <= 0)),
            "max_abs_theta": hyper.get("max_abs_theta"),
            "fallback": fit.get("n_fallback"),
            "nonfinite_g": fit.get("n_nonfinite_g"),
            "subject_flips": fit.get("n_flipped"),
            "rho": rho_summary,
        })

    print("| task | model | EM | last step | converged | eig min (prior) | "
          "eig min (lik only) | max|theta| | rho |")
    print("|---|---|---:|---:|---|---:|---:|---:|---|")
    for r in rows:
        print(f"| {r['task']} | {r['model']} | {r['em']} | {r['last_step']:.6g} | "
              f"{r['converged']} | {r['eig_prior_min']:.6g} | "
              f"{r['eig_lik_min']:.6g} | {float(r['max_abs_theta']):.4g} | "
              f"{r['rho'] or '—'} |")

    print("\n结构审计：", "PASS" if not errors else "FAIL")
    for e in errors:
        print("  -", e)
    print("EM 收敛：", "PASS" if all(r["converged"] for r in rows) else
          f"FAIL（0/{len(rows)} 达到 step<1e-4）")
    m1 = [r for r in rows if r["model"] == "M-T1"]
    m3 = [r for r in rows if r["model"] == "M-T3"]
    print("M-T1 纯似然 Hessian：",
          f"{sum(r['eig_lik_min'] > 0 for r in m1)}/{len(m1)} 组正定")
    print("M-T3 纯似然 Hessian：",
          f"{sum(r['eig_lik_min'] > 0 for r in m3)}/{len(m3)} 组正定")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
