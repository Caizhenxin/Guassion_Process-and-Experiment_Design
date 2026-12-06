# -*- coding: utf-8 -*-
"""Cheap checks for warm-start M-T3 continuation."""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent.parent
sys.path.insert(0, str(EXP))
sys.path.insert(0, str(ROOT / "1_Code" / "DDM_Core"))

import hier  # noqa: E402
import stage8_phase_a_continue_mt3 as C  # noqa: E402

fails = []
n_ok = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global n_ok
    if ok:
        n_ok += 1
    else:
        fails.append(name)
    print(("✅ " if ok else "❌ ") + name + (f"：{detail}" if detail else ""))


def main() -> int:
    subs = [
        hier.make_subject(
            lambda x, t=t: -0.5 * float(((x[0] - t) / 0.5) ** 2),
            [-5.0], [5.0], ["x"])
        for t in (1.0, 1.2)
    ]
    calls = []
    fit = hier.hier_fit(
        subs, x_init=[np.array([0.5]), np.array([0.5])],
        mu_init=np.array([0.5]), log_sigma_init=np.array([-1.0]),
        n_em=3, tol=0.0,
        iteration_callback=lambda state: calls.append(state))
    check("C1 log_sigma_init 可传向量并保持续算状态",
          len(calls) == 3 and len(calls[-1]["log_sigma"]) == 1
          and np.asarray(calls[-1]["x_next"]).shape == (2, 1))
    check("C2 每轮 callback 均提供可恢复的 μ/logσ/modes/step",
          all({"mu", "log_sigma", "x_next", "step"} <= set(x) for x in calls)
          and fit["n_em_used"] == 3)

    bad = False
    try:
        hier.hier_fit(subs, n_em=1, log_sigma_init=[0.1, 0.2])
    except ValueError:
        bad = True
    check("C3 错误长度的 log_sigma_init 显式报错", bad)

    base = C.BASE_OUT
    people = C.load_participants(base)
    check("C4 continuation 固定使用 Phase A 的 29 人",
          len(people) == 29
          and {g: sum(p["group"] == g for p in people) for g in C.GROUPS}
          == dict(C.PA.EXPECTED_GROUPS))

    all_ok = True
    detail = []
    for g in C.GROUPS:
        result, _, _ = C.load_base_fit(base, g)
        fit0 = result["fit"]
        ok = (result.get("fit_only") is True and result.get("loo") is None
              and fit0.get("n_em_used") == 12 and fit0.get("k") == 8)
        all_ok &= ok
        detail.append(f"G{g}:n={len(fit0.get('modes') or [])}")
    check("C5 四个 M-T3 基础 checkpoint 均为 fit-only、k=8、12 轮",
          all_ok, " ".join(detail))

    args = argparse.Namespace(
        base_out=base, out=C.DEFAULT_OUT, max_add_em=96,
        tol=1e-4, resume=True, job_id=None)
    cmd = C.build_worker_command(args, 2)
    check("C6 worker 命令固定 M-T3 continuation，不携带 M-T1/LOO/PPC",
          "--worker" in cmd and "--group" in cmd and "--resume" in cmd
          and not any(x in cmd for x in ("M-T1", "--loo-level", "--n-ppc")))

    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        args.out = out
        st = {
            "generated_at": "2026-12-02 12:00:00",
            "started_at": "2026-12-02 11:00:00",
            "state": "running", "done": 1, "total": 4,
            "target_tol": 1e-4, "max_add_em": 96,
            "scope": "本轮设计仅运行 M-T3；M-T1/LOO/ELPD/PPC 按计划未运行（不是报错）",
            "tasks": [
                {"group": g, "n_subjects": C.PA.EXPECTED_GROUPS[g],
                 "state": "running", "completed_add": 0, "total_em": 12,
                 "last_step": 0.03, "converged": False,
                 "likelihood_only_min_eigval": 1.0, "pid": None}
                for g in C.GROUPS
            ],
        }
        C.emit_board(args, st)
        h = (out / "status.html").read_text(encoding="utf-8")
        check("C7 continuation 看板正常落盘且明确标出边界",
              (out / "status.json").is_file() and "按计划未运行" in h)

    old_cfg = C.state_config(args, 1, "abc")
    new_args = argparse.Namespace(
        base_out=base, out=C.DEFAULT_OUT, max_add_em=192,
        tol=1e-4, resume=True, job_id=None)
    new_cfg = C.state_config(new_args, 1, "abc")
    check("C8 允许只放宽最大轮数，并拒绝其他配置漂移",
          C.config_compatible(old_cfg, new_cfg)
          and not C.config_compatible(old_cfg, {**new_cfg, "target_tol": 1e-3}))

    print(f"\n共 {n_ok + len(fails)} 项，未通过 {len(fails)} 项"
          + (f"：{', '.join(fails)}" if fails else "。"))
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
