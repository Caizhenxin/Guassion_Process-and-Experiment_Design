# -*- coding: utf-8 -*-
"""Stage 8 Phase A: 29-person fit-only, eight group x model workers.

Scope is intentionally narrow:

* participants: current main-analysis N=29 (8/6/8/7), excluding G3_S1 by
  the pre-existing intake hard threshold;
* models: M-T1 and M-T3, fit only (no PSIS-LOO / ELPD);
* estimation: n_em=12, n_x=81, analytic Louis hyper-Hessian;
* P is constant within subject, so beta_P and beta_SP are neutralised rather
  than allowing a fixed offset to be absorbed into d_ref;
* each worker writes to its own output directory and keeps model checkpoints.

The output is a gate for the next decision, not a claim of complete formal
model comparison.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import numpy as np
import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "1_Code" / "DDM_Core"))

import stage8_stage_in as SI                      # noqa: E402

DEFAULT_OUT = ROOT / "2_Data" / "Real_Data" / "New_Design" / "_pipeline" / "stage8_phase_a"
HARD_EXCLUDE = {"3-1"}                            # G3_S1; rule documented 2026-10-24
EXPECTED_GROUPS = {1: 8, 2: 6, 3: 8, 4: 7}

_status_lock = threading.Lock()
_orchestrator_lock = None


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def main29(data: Path) -> list[dict]:
    """Return the current 29 main-analysis participant records."""
    tab = SI.screen(data, "w1800")
    rows = tab[(tab["tier"] == "main")
               & (~tab["subject_id"].isin(HARD_EXCLUDE))].copy()
    rows = rows.sort_values(["group", "subject"])
    counts = {int(k): int(v) for k, v in rows["group"].value_counts().items()}
    if len(rows) != 29 or counts != EXPECTED_GROUPS:
        raise SystemExit(
            f"主分析名单不是预期的 29 人（8/6/8/7）：N={len(rows)}、groups={counts}。"
            "拒绝在口径漂移时自动开跑。")
    out = []
    for _, r in rows.iterrows():
        g, s = int(r["group"]), int(r["subject"])
        p = data / f"Condition {g}" / f"exp_group{g}_subject{s}.txt"
        if not p.is_file():
            raise SystemExit(f"缺少 Stage 8 输入：{p}")
        out.append({"group": g, "subject": s, "id": f"G{g}_S{s}", "path": str(p),
                    "w1800_omit": float(r["omit_w1800"])})
    return out


def build_tasks(people: list[dict], models: list[str]) -> list[dict]:
    tasks = []
    for g in sorted(EXPECTED_GROUPS):
        files = [p["path"] for p in people if p["group"] == g]
        for model in models:
            tasks.append({
                "id": f"g{g}_{model}",
                "group": g,
                "model": model,
                "n_subjects": len(files),
                "files": files,
                "state": "pending",
                "returncode": None,
                "seconds": None,
                "pid": None,
                "started_at": None,
                "finished_at": None,
            })
    return tasks


def write_status(path: Path, people: list[dict], tasks: list[dict],
                 state: str, started_at: str) -> None:
    with _status_lock:
        payload = {
            "generated_at": now(),
            "started_at": started_at,
            "state": state,
            "orchestrator_pid": os.getpid(),
            "n_subjects": len(people),
            "groups": {str(g): n for g, n in EXPECTED_GROUPS.items()},
            "tasks_done": sum(t["state"] in {"done", "failed", "skipped"} for t in tasks),
            "tasks_total": len(tasks),
            "tasks": tasks,
        }
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)


def write_pid_record(path: Path) -> None:
    """Atomically publish this orchestrator's PID for the independent watcher."""
    payload = {
        "pid": os.getpid(),
        "create_time": float(psutil.Process(os.getpid()).create_time()),
        "written_at": now(),
    }
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                   encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def acquire_orchestrator_lock(out_dir: Path):
    """Take an OS-released singleton lock; a stale file cannot block resume."""
    global _orchestrator_lock
    lock_path = out_dir / ".orchestrator.lock"
    fh = lock_path.open("a+b")
    if fh.tell() == 0:
        fh.write(b"\0")
        fh.flush()
    fh.seek(0)
    try:
        import msvcrt
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        fh.close()
        return None
    _orchestrator_lock = fh
    return fh


def release_orchestrator_lock() -> None:
    global _orchestrator_lock
    if _orchestrator_lock is None:
        return
    try:
        import msvcrt
        _orchestrator_lock.seek(0)
        msvcrt.locking(_orchestrator_lock.fileno(), msvcrt.LK_UNLCK, 1)
    except OSError:
        pass
    _orchestrator_lock.close()
    _orchestrator_lock = None


def worker_command(task: dict, task_out: Path, args) -> list[str]:
    cmd = [
        sys.executable, "-X", "utf8", "-u",
        str(ROOT / "1_Code" / "DDM_Core" / "stage8_run.py"),
        "--data", *task["files"],
        "--out", str(task_out),
        "--models", task["model"],
        "--fit-only",
        "--n-em", str(args.n_em),
        "--n-draws", str(args.n_draws),
        "--n-x", str(args.n_x),
        "--n-ppc", str(args.n_ppc),
        "--hyper-method", "analytic",
        "--p-between-neutral",
        "--seed", str(args.seed),
    ]
    if args.resume:
        cmd.append("--resume")
    return cmd


def run_task(task: dict, args, tasks: list[dict], status_path: Path,
             people: list[dict], started_at: str) -> dict:
    task_out = args.out / "tasks" / task["id"]
    task_out.mkdir(parents=True, exist_ok=True)
    log = args.out / "logs" / f"{task['id']}.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    cmd = worker_command(task, task_out, args)
    task.update({"state": "running", "started_at": now(), "command": cmd,
                 "log": str(log), "out": str(task_out)})
    write_status(status_path, people, tasks, "running", started_at)
    env = dict(os.environ)
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "NUMEXPR_NUM_THREADS"):
        env[key] = "1"
    t0 = time.time()
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    proc = None
    try:
        with log.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write("$ " + " ".join(cmd) + "\n\n")
            fh.flush()
            proc = subprocess.Popen(cmd, cwd=str(ROOT), stdout=fh,
                                    stderr=subprocess.STDOUT, env=env,
                                    creationflags=flags)
            task.update({"pid": proc.pid})
            write_status(status_path, people, tasks, "running", started_at)
        code = int(proc.wait())
    except Exception as exc:                                      # noqa: BLE001
        code = 999
        if proc is not None and proc.poll() is None:
            proc.kill()
        with log.open("a", encoding="utf-8", newline="\n") as fh:
            fh.write(f"\nORCHESTRATOR EXCEPTION: {type(exc).__name__}: {exc}\n")
    task.update({
        "returncode": code,
        "seconds": float(time.time() - t0),
        "finished_at": now(),
        "state": "done" if code == 0 else "failed",
    })
    write_status(status_path, people, tasks, "running", started_at)
    return task


def aggregate(args, people: list[dict], tasks: list[dict]) -> None:
    merged = {"config": {
        "n_em": args.n_em, "n_draws": args.n_draws, "n_x": args.n_x,
        "n_ppc": args.n_ppc, "hyper_method": "analytic", "fit_only": True,
        "p_between_neutral": True, "seed": args.seed,
    }, "participants": people, "groups": {}}
    rows = []
    for task in tasks:
        g, model = int(task["group"]), task["model"]
        bucket = merged["groups"].setdefault(str(g), {})
        result_file = Path(task["out"]) / f"stage8_group_{g}.json"
        row = {"task": task["id"], "state": task["state"],
               "seconds": task["seconds"], "returncode": task["returncode"]}
        if result_file.is_file():
            obj = json.loads(result_file.read_text(encoding="utf-8"))
            res = (obj.get("results") or {}).get(model)
            if res is not None:
                bucket[model] = res
                fit = res.get("fit") or {}
                hy = res.get("hyper") or {}
                eig = np.asarray(hy.get("eigval") or [], dtype=float)
                row.update({
                    "n_em_used": fit.get("n_em_used"),
                    "n_flipped": hy.get("n_flipped"),
                    "eig_min": float(eig.min()) if eig.size else None,
                    "eig_max": float(eig.max()) if eig.size else None,
                    "max_abs_theta": hy.get("max_abs_theta"),
                })
        rows.append(row)
    (args.out / "phase_a_results.json").write_text(
        json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")

    L = ["# Stage 8 Phase A · 29 人 fit-only", "",
         f"- 生成时间：{now()}",
         "- 样本：29 人（8/6/8/7），已排除 G3_S1（事前硬阈值）",
         f"- 配置：n_em={args.n_em}、n_x={args.n_x}、n_draws={args.n_draws}、"
         "analytic Hessian、P 组内中性化",
         "- 边界：**没有运行 PSIS-LOO/ELPD**；本结果只用于参数估计和 M-T1 门控。", "",
         "| 任务 | 状态 | 秒 | EM 轮 | n_flipped | eig_min | eig_max | max|θ| |",
         "|---|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        def fmt(x, digits=3):
            return "—" if x is None else f"{float(x):.{digits}g}"
        L.append(f"| {r['task']} | {r['state']} | {fmt(r['seconds'], 1)} | "
                 f"{r.get('n_em_used', '—')} | {r.get('n_flipped', '—')} | "
                 f"{fmt(r.get('eig_min'))} | {fmt(r.get('eig_max'))} | "
                 f"{fmt(r.get('max_abs_theta'))} |")
    L += ["", "## 门控规则", "",
          "- M-T3 Hessian 正定：用于主参数与后续 M-T3 PPC。",
          "- M-T1 Hessian 非正定：停止该模型的 LOO，报告“本设计下不可识别”。",
          "- 只有 M-T1 通过门控，才进入 trial-level LOO；先 n_draws=25。"]
    (args.out / "phase_a_summary.md").write_text("\n".join(L) + "\n",
                                                 encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Stage 8 Phase A: 29-person fit-only")
    ap.add_argument("--data", default=str(ROOT / "2_Data" / "Real_Data" / "New_Design"))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--models", nargs="+", choices=("M-T1", "M-T3"),
                    default=["M-T1", "M-T3"])
    ap.add_argument("--n-em", type=int, default=12)
    ap.add_argument("--n-draws", type=int, default=50)
    ap.add_argument("--n-x", type=int, default=81)
    ap.add_argument("--n-ppc", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    args.data = Path(args.data).resolve()
    args.out = Path(args.out).resolve()
    args.out.mkdir(parents=True, exist_ok=True)
    if acquire_orchestrator_lock(args.out) is None:
        print(f"⏸ 另一个 Phase A 编排器正在写 {args.out}（锁被占用）⇒ 本进程退出")
        return 2

    people = main29(args.data)
    tasks = build_tasks(people, list(dict.fromkeys(args.models)))
    status_path = args.out / "status.json"
    started_at = now()
    if not args.dry_run:
        write_pid_record(args.out / "orchestrator.json")
    write_status(status_path, people, tasks, "dry-run" if args.dry_run else "running",
                 started_at)
    (args.out / "participants.json").write_text(
        json.dumps(people, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Phase A：{len(people)} 人、{len(tasks)} 个 group×model 任务、"
          f"workers={args.workers}")
    if args.dry_run:
        for t in tasks:
            print(f"[dry-run] {t['id']}: {t['n_subjects']} 人")
        release_orchestrator_lock()
        return 0

    failed = []
    with ThreadPoolExecutor(max_workers=max(1, min(args.workers, len(tasks)))) as pool:
        futs = [pool.submit(run_task, t, args, tasks, status_path, people, started_at)
                for t in tasks]
        for fut in as_completed(futs):
            t = fut.result()
            print(f"[{t['state']}] {t['id']} {t['seconds']:.0f}s"
                  f"（{t['n_subjects']} 人）", flush=True)
            if t["state"] != "done":
                failed.append(t["id"])

    aggregate(args, people, tasks)
    final = "failed" if failed else "done"
    write_status(status_path, people, tasks, final, started_at)
    print(f"\nPhase A {final}：{args.out / 'phase_a_summary.md'}")
    if failed:
        print("失败任务：" + "、".join(failed), file=sys.stderr)
    release_orchestrator_lock()
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
