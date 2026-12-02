# -*- coding: utf-8 -*-
"""Cheap checks for the scheduled Stage 8 Phase A orchestrator."""
from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent.parent
sys.path.insert(0, str(EXP))
sys.path.insert(0, str(ROOT / "1_Code" / "DDM_Core"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import stage8_phase_a as PA                       # noqa: E402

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
    data = ROOT / "2_Data" / "Real_Data" / "New_Design"
    people = PA.main29(data)
    groups = {g: sum(p["group"] == g for p in people) for g in (1, 2, 3, 4)}
    check("A1 主分析恰好 29 人、8/6/8/7",
          len(people) == 29 and groups == PA.EXPECTED_GROUPS, str(groups))
    check("A2 G3_S1 被事前硬阈值排除", "G3_S1" not in {p["id"] for p in people})
    check("A3 文件存在且路径唯一",
          all(Path(p["path"]).is_file() for p in people)
          and len({p["path"] for p in people}) == 29)

    tasks = PA.build_tasks(people, ["M-T1", "M-T3"])
    check("A4 8 个 group×model 任务",
          len(tasks) == 8
          and {(t["group"], t["model"], t["n_subjects"]) for t in tasks}
          == {(g, m, n) for g, n in groups.items() for m in ("M-T1", "M-T3")})

    args = argparse.Namespace(n_em=12, n_draws=50, n_x=81, n_ppc=0,
                              hyper_method="analytic", seed=0, resume=False)
    cmd = PA.worker_command(tasks[0], Path("OUT"), args)
    text = " ".join(cmd)
    check("A5 worker 命令为 fit-only + analytic + P-neutral，且不跑 LOO",
          "--fit-only" in cmd and "--hyper-method analytic" in text
          and "--p-between-neutral" in cmd and "--models" in cmd
          and "--n-ppc 0" in text)

    with tempfile.TemporaryDirectory() as td:
        rc = PA.main(["--data", str(data), "--out", td, "--dry-run"])
        st = json.loads((Path(td) / "status.json").read_text(encoding="utf-8"))
        check("A6 dry-run 写出 29 人、8 任务状态且不启动拟合",
              rc == 0 and st["n_subjects"] == 29 and st["tasks_total"] == 8
              and st["state"] == "dry-run")
        lock1 = PA.acquire_orchestrator_lock(Path(td))
        lock2 = PA.acquire_orchestrator_lock(Path(td))
        check("A7 编排器单例锁拒绝重复启动，且非残留文件锁",
              lock1 is not None and lock2 is None)
        PA.release_orchestrator_lock()

    print(f"\n共 {n_ok + len(fails)} 项，未通过 {len(fails)} 项"
          + (f"：{', '.join(fails)}" if fails else "。"))
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
