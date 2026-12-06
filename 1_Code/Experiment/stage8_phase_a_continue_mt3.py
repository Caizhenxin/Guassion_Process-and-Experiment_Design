# -*- coding: utf-8 -*-
"""Continue only the four M-T3 fits from the completed Stage 8 Phase A run.

The base run stopped at ``n_em=12`` with all four M-T3 tasks above the
``1e-4`` convergence threshold.  This program warm-starts each M-T3 fit from
the saved per-subject modes and population hyperparameters.  It does not
recompute M-T1, LOO, ELPD or PPC.

Every completed EM iteration is atomically persisted.  A Task Scheduler
``pythonw.exe`` entry can therefore resume the parent after a session/console
disconnect without producing a visible cmd window.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DDM = ROOT / "1_Code" / "DDM_Core"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(DDM))
sys.path.insert(0, str(ROOT / "1_Code" / "Tools"))

import hier  # noqa: E402
import stage8_phase_a as PA  # noqa: E402
import stage8_run as SR  # noqa: E402
from mapping import MappingParams  # noqa: E402

BASE_OUT = ROOT / "2_Data" / "Real_Data" / "New_Design" / "_pipeline" / "stage8_phase_a"
DEFAULT_OUT = ROOT / "2_Data" / "Real_Data" / "New_Design" / "_pipeline" / "stage8_phase_a_mt3_continue"
GROUPS = (1, 2, 3, 4)
MODEL = "M-T3"
_parent_lock = None
_worker_lock = None
_stdout_handle = None


def now() -> str:
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")


def jsonable(value):
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    return value


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(jsonable(payload), ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def setup_hidden_stdout(out_dir: Path, name: str) -> None:
    """pythonw has no stdout; give every running mode a durable text log."""
    global _stdout_handle
    if sys.stdout is not None and sys.stderr is not None:
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    _stdout_handle = (out_dir / name).open("a", encoding="utf-8", buffering=1)
    sys.stdout = _stdout_handle
    sys.stderr = _stdout_handle


def acquire_lock(path: Path, kind: str):
    fh = path.open("a+b")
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
    print(f"[{now()}] acquired {kind} lock {path}")
    return fh


def write_process_record(path: Path, mode: str, group: int | None = None) -> dict:
    p = psutil.Process(os.getpid())
    payload = {
        "pid": p.pid,
        "create_time": float(p.create_time()),
        "mode": mode,
        "group": group,
        "written_at": now(),
    }
    atomic_json(path, payload)
    return payload


def record_alive(path: Path, mode: str, group: int | None = None) -> dict | None:
    record = read_json(path)
    try:
        p = psutil.Process(int(record["pid"]))
        if abs(float(p.create_time()) - float(record["create_time"])) > 3:
            return None
        cmd = " ".join(p.cmdline())
        if Path(__file__).name not in cmd or f"--{mode}" not in cmd:
            return None
        if group is not None and f"--group {group}" not in cmd:
            return None
        return record
    except (KeyError, ValueError, psutil.NoSuchProcess, psutil.AccessDenied, OSError):
        return None


def task_dir(out_dir: Path, group: int) -> Path:
    return out_dir / "tasks" / f"g{group}_{MODEL}"


def progress_path(out_dir: Path, group: int) -> Path:
    return task_dir(out_dir, group) / "progress.json"


def result_path(out_dir: Path, group: int) -> Path:
    return task_dir(out_dir, group) / "continuation_result.json"


def base_result_path(base_out: Path, group: int) -> Path:
    return base_out / "tasks" / f"g{group}_{MODEL}" / f"stage8_group_{group}.json"


def load_participants(base_out: Path) -> list[dict]:
    people = read_json(base_out / "participants.json")
    if not isinstance(people, list):
        raise SystemExit(f"缺少或损坏：{base_out / 'participants.json'}")
    counts = {g: sum(int(p["group"]) == g for p in people) for g in GROUPS}
    if len(people) != 29 or counts != dict(PA.EXPECTED_GROUPS):
        raise SystemExit(f"Phase A 参与者不是预期 29 人：N={len(people)} groups={counts}")
    return people


def files_for_group(people: list[dict], group: int) -> list[str]:
    files = [p["path"] for p in people if int(p["group"]) == group]
    if len(files) != PA.EXPECTED_GROUPS[group]:
        raise SystemExit(f"G{group} 文件数不是 {PA.EXPECTED_GROUPS[group]}：{len(files)}")
    return files


def load_base_fit(base_out: Path, group: int) -> tuple[dict, dict, str]:
    path = base_result_path(base_out, group)
    obj = read_json(path)
    result = ((obj.get("results") or {}).get(MODEL) or {})
    if not result or not result.get("fit_only") or result.get("loo") is not None:
        raise SystemExit(f"{path} 不是可续算的 M-T3 fit-only 结果")
    fit = result.get("fit") or {}
    if int(fit.get("k", -1)) != 8 or len(fit.get("modes") or []) != PA.EXPECTED_GROUPS[group]:
        raise SystemExit(f"{path} 的 k/人数不符合 M-T3 continuation 前置条件")
    if not fit.get("mu") or not fit.get("log_sigma") or not fit.get("modes"):
        raise SystemExit(f"{path} 缺少 mu/log_sigma/modes")
    return result, obj, sha256(path)


def build_subjects(files: list[str]):
    p_base = MappingParams(shape_model="lin").replace(beta_P=0.0, beta_SP=0.0)
    people, rejected = SR.collect([Path(f) for f in files], None, p_base)
    if rejected or len(people) != len(files):
        raise SystemExit(f"重新载入数据失败：people={len(people)} rejected={rejected}")
    subs = SR._subjects(people, rho_free=False, n_x=81)
    return people, subs


def state_config(args, group: int, base_sha: str) -> dict:
    return {
        "model": MODEL,
        "group": group,
        "base_out": str(Path(args.base_out).resolve()),
        "base_groupsha256": base_sha,
        "n_x": 81,
        "n_draws": 50,
        "seed": 0,
        "p_between_neutral": True,
        "target_tol": float(args.tol),
        "max_add_em": int(args.max_add_em),
    }


def config_compatible(saved: dict, requested: dict, *, allow_extend: bool = True) -> bool:
    """Allow increasing the iteration cap without invalidating saved EM state."""
    if not isinstance(saved, dict):
        return False
    if saved == requested:
        return True
    keys = ["model", "group", "base_out", "base_groupsha256", "n_x",
            "n_draws", "seed", "p_between_neutral", "target_tol"]
    if any(saved.get(k) != requested.get(k) for k in keys):
        return False
    try:
        old_cap = int(saved.get("max_add_em"))
        new_cap = int(requested.get("max_add_em"))
    except (TypeError, ValueError):
        return False
    return allow_extend and new_cap > old_cap


def write_worker_progress(out_dir: Path, group: int, state: dict) -> None:
    atomic_json(progress_path(out_dir, group), state)


def worker_python() -> str:
    exe = Path(sys.executable)
    if exe.name.lower() == "pythonw.exe":
        console = exe.with_name("python.exe")
        if console.is_file():
            return str(console)
    return str(exe)


def build_worker_command(args, group: int) -> list[str]:
    cmd = [
        worker_python(), "-X", "utf8", "-u", str(Path(__file__).resolve()),
        "--worker", "--group", str(group),
        "--base-out", str(Path(args.base_out).resolve()),
        "--out", str(Path(args.out).resolve()),
        "--max-add-em", str(args.max_add_em),
        "--tol", str(args.tol),
    ]
    if args.resume:
        cmd.append("--resume")
    return cmd


def worker_main(args) -> int:
    global _worker_lock
    group = int(args.group)
    out_dir = Path(args.out).resolve()
    tdir = task_dir(out_dir, group)
    tdir.mkdir(parents=True, exist_ok=True)
    lk = acquire_lock(tdir / ".continue.lock", f"worker G{group}")
    if lk is None:
        print(f"[{now()}] G{group} 已有 worker 持锁，本进程退出")
        return 0
    _worker_lock = lk
    write_process_record(tdir / "worker.json", "worker", group)

    people_all = load_participants(Path(args.base_out).resolve())
    base_result, _, base_sha = load_base_fit(Path(args.base_out).resolve(), group)
    cfg = state_config(args, group, base_sha)
    final_path = result_path(out_dir, group)
    existing = read_json(final_path)
    if args.resume and existing:
        old_cap = int((existing.get("config") or {}).get("max_add_em") or 0)
        compatible = config_compatible(existing.get("config") or {}, cfg)
        if (existing.get("config") == cfg
                or (compatible and existing.get("converged"))
                or (compatible and old_cap >= int(args.max_add_em))):
            print(f"[{now()}] G{group} continuation result 已存在且配置一致 ⇒ 复用")
            return 0
        if not compatible:
            raise SystemExit(f"{final_path} 的配置与本次不一致")
        print(f"[{now()}] G{group} 从未收敛结果扩展到 {args.max_add_em} 轮")

    files = files_for_group(people_all, group)
    people, subs = build_subjects(files)
    base_fit = base_result["fit"]
    base_history = list(base_fit.get("history") or [])
    base_n = len(base_history)
    state_file = tdir / "continuation_state.json"
    state = read_json(state_file)
    if args.resume and state:
        if not config_compatible(state.get("config") or {}, cfg):
            raise SystemExit(f"{state_file} 的配置与本次不一致")
        state["config"] = cfg
        print(f"[{now()}] G{group} 从 EM {state.get('completed_add', 0)} 个追加轮恢复")
    else:
        state = {
            "config": cfg,
            "state": "running",
            "started_at": now(),
            "completed_add": 0,
            "history_continue": [],
            "last_step": base_history[-1]["step"] if base_history else None,
            "x_next": base_fit["modes"],
            "mu": base_fit["mu"],
            "log_sigma": base_fit["log_sigma"],
        }
        write_worker_progress(out_dir, group, state)
        atomic_json(state_file, state)

    completed = int(state.get("completed_add") or 0)
    remaining = max(0, int(args.max_add_em) - completed)

    def callback(cb: dict) -> None:
        nonlocal completed, state
        completed += 1
        entry = {
            "it": base_n + completed - 1,
            "step": float(cb["step"]),
            "mu": cb["mu"],
            "log_sigma": cb["log_sigma"],
            "log_marginal_sum": float(cb["log_marginal_sum"]),
        }
        hist = list(state.get("history_continue") or [])
        hist.append(entry)
        state = {
            "config": cfg,
            "state": "running",
            "started_at": state.get("started_at") or now(),
            "completed_add": completed,
            "total_em": base_n + completed,
            "last_step": float(cb["step"]),
            "converged": float(cb["step"]) < float(args.tol),
            "x_next": cb["x_next"],
            "mu": cb["mu"],
            "log_sigma": cb["log_sigma"],
            "history_continue": hist,
            "n_flipped_subject": int(cb["n_flipped"]),
            "n_fallback": int(cb["n_fallback"]),
            "n_nonfinite_g": int(cb["n_nonfinite_g"]),
            "updated_at": now(),
        }
        atomic_json(state_file, state)
        write_worker_progress(out_dir, group, state)
        print(f"[{now()}] G{group} add EM {completed}/{args.max_add_em}: "
              f"step={float(cb['step']):.6g}", flush=True)

    t0 = time.time()
    fit = hier.hier_fit(
        subs,
        x_init=[np.asarray(x, float) for x in state["x_next"]],
        mu_init=np.asarray(state["mu"], float),
        log_sigma_init=np.asarray(state["log_sigma"], float),
        n_em=remaining,
        tol=float(args.tol),
        iteration_callback=callback,
    )
    history_continue = list(state.get("history_continue") or [])
    fit["history"] = base_history + history_continue
    fit["n_em_used_add"] = len(history_continue)
    fit["n_em_used_total"] = base_n + len(history_continue)
    fit["n_em_used"] = fit["n_em_used_total"]
    fit["continued_from_phase_a"] = True
    converged = bool(history_continue and
                     float(history_continue[-1]["step"]) < float(args.tol))

    hyper = hier.hyper_draws(subs, fit, n_draws=50, seed=0, method="analytic")
    lik_only = hier.hyper_hessian_analytic(
        fit["modes"], fit["covs"], fit["mu"], fit["log_sigma"], with_prior=False)
    eig_lik = np.linalg.eigvalsh(-0.5 * (lik_only["H"] + lik_only["H"].T))
    result = {
        "config": cfg,
        "model": MODEL,
        "group": group,
        "n_subjects": len(subs),
        "k": fit["k"],
        "fit": fit,
        "hyper": hyper,
        "hyper_likelihood_only": {
            "eigval": eig_lik,
            "n_nonpositive": int(np.sum(eig_lik <= 0)),
            "min_eigval": float(eig_lik.min()),
            "max_eigval": float(eig_lik.max()),
        },
        "fit_only": True,
        "continuous_scope": "M-T3 only; no M-T1, LOO, ELPD or PPC",
        "converged": converged,
        "base_phase_a_seconds": float(base_result.get("seconds") or 0),
        "continuation_seconds": float(time.time() - t0),
        "finished_at": now(),
    }
    atomic_json(tdir / f"stage8_model_g{group}_{MODEL}.json", result)
    atomic_json(tdir / f"stage8_group_{group}.json",
                {"tag": str(group), "results": {MODEL: result}})
    atomic_json(final_path, result)
    final_state = dict(state)
    final_state.update({
        "state": "done_converged" if converged else "done_max_iter",
        "converged": converged,
        "finished_at": now(),
        "continuation_seconds": result["continuation_seconds"],
        "likelihood_only_min_eigval": float(eig_lik.min()),
    })
    atomic_json(state_file, final_state)
    write_worker_progress(out_dir, group, final_state)
    print(f"[{now()}] G{group} M-T3 continuation 完成：total EM={fit['n_em_used']}、"
          f"last step={fit['history'][-1]['step']:.6g}、converged={converged}、"
          f"lik-only min eig={eig_lik.min():.6g}")
    return 0


def task_progress(out_dir: Path, group: int) -> dict:
    p = read_json(progress_path(out_dir, group))
    r = read_json(result_path(out_dir, group))
    if r:
        p = dict(p)
        p.update({
            "state": "done_converged" if r.get("converged") else "done_max_iter",
            "converged": bool(r.get("converged")),
            "total_em": (r.get("fit") or {}).get("n_em_used"),
            "last_step": ((r.get("fit") or {}).get("history") or [{}])[-1].get("step"),
            "likelihood_only_min_eigval": (r.get("hyper_likelihood_only") or {}).get("min_eigval"),
        })
    return p


def parent_status(args, started_at: str, procs: dict[int, subprocess.Popen],
                  adopted: dict[int, dict]) -> dict:
    out_dir = Path(args.out).resolve()
    tasks = []
    for g in GROUPS:
        prog = task_progress(out_dir, g)
        proc = procs.get(g)
        adopted_rec = adopted.get(g)
        alive = bool(proc and proc.poll() is None) or bool(
            adopted_rec and record_alive(task_dir(out_dir, g) / "worker.json", "worker", g))
        if result_path(out_dir, g).is_file():
            state = "done_converged" if prog.get("converged") else "done_max_iter"
        elif alive:
            state = "running"
        elif proc is not None:
            state = "failed" if proc.returncode else "exited"
        else:
            state = prog.get("state") or "waiting"
        tasks.append({
            "group": g,
            "n_subjects": PA.EXPECTED_GROUPS[g],
            "state": state,
            "completed_add": int(prog.get("completed_add") or 0),
            "total_em": int(prog.get("total_em") or 12),
            "last_step": prog.get("last_step"),
            "converged": bool(prog.get("converged")),
            "likelihood_only_min_eigval": prog.get("likelihood_only_min_eigval"),
            "pid": (proc.pid if proc else (adopted_rec or {}).get("pid")),
        })
    done = sum(t["state"].startswith("done_") for t in tasks)
    return {
        "generated_at": now(),
        "started_at": started_at,
        "state": "done" if done == len(GROUPS) else "running",
        "done": done,
        "total": len(GROUPS),
        "target_tol": float(args.tol),
        "max_add_em": int(args.max_add_em),
        "tasks": tasks,
        "scope": "本轮设计仅运行 M-T3；M-T1/LOO/ELPD/PPC 按计划未运行（不是报错）",
    }


def render_md(st: dict) -> str:
    lines = [
        f"# Stage 8 Phase A · M-T3 continuation（{st['generated_at']}）", "",
        f"- 状态：{st['done']}/{st['total']} 组完成",
        f"- 目标：追加 EM 至 step < {st['target_tol']:g}，最多 {st['max_add_em']} 轮",
        f"- 边界：{st['scope']}", "",
        "| 组 | 人数 | 状态 | 追加轮 | 总EM | last step | converged | lik-only min eig | PID |",
        "|---|---:|---|---:|---:|---:|---|---:|---:|",
    ]
    for t in st["tasks"]:
        step = "—" if t["last_step"] is None else f"{float(t['last_step']):.6g}"
        eig = ("—" if t["likelihood_only_min_eigval"] is None else
               f"{float(t['likelihood_only_min_eigval']):.6g}")
        lines.append(
            f"| {t['group']} | {t['n_subjects']} | {t['state']} | "
            f"{t['completed_add']} | {t['total_em']} | {step} | "
            f"{t['converged']} | {eig} | {t['pid'] or '—'} |")
    return "\n".join(lines) + "\n"


def render_html(st: dict) -> str:
    rows = []
    for t in st["tasks"]:
        step = "—" if t["last_step"] is None else f"{float(t['last_step']):.6g}"
        eig = ("—" if t["likelihood_only_min_eigval"] is None else
               f"{float(t['likelihood_only_min_eigval']):.6g}")
        rows.append(
            f"<tr><td>G{t['group']}</td><td>{t['n_subjects']}</td><td>{t['state']}</td>"
            f"<td>{t['completed_add']}</td><td>{t['total_em']}</td><td>{step}</td>"
            f"<td>{t['converged']}</td><td>{eig}</td><td>{t['pid'] or '—'}</td></tr>")
    return f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="15"><title>M-T3 continuation</title>
<style>body{{font-family:"Microsoft YaHei",system-ui;background:#f6f8fa;padding:24px;color:#1f2328}}
.card{{max-width:1080px;margin:auto;background:#fff;border:1px solid #d0d7de;border-radius:14px;padding:20px}}
table{{border-collapse:collapse;width:100%;margin-top:16px}}th,td{{border-bottom:1px solid #d8dee4;padding:8px;text-align:left}}
.warn{{background:#fff8c5;padding:10px;border-radius:8px}}</style></head><body><div class="card">
<h2>Stage 8 Phase A · M-T3 warm-start continuation</h2>
<p><b>{st['done']}/{st['total']} 组完成</b> · target tol {st['target_tol']:g} · max add EM {st['max_add_em']}</p>
<div class="warn">{st['scope']}</div>
<table><thead><tr><th>组</th><th>人数</th><th>状态</th><th>追加轮</th><th>总 EM</th>
<th>last step</th><th>converged</th><th>lik-only min eig</th><th>PID</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<p>更新时间：{st['generated_at']}</p></div></body></html>"""


def disable_scheduled_task(name: str | None) -> None:
    if not name:
        return
    try:
        subprocess.run(
            ["schtasks.exe", "/Change", "/TN", name, "/DISABLE"],
            check=False, capture_output=True, text=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except OSError as exc:
        print(f"停用计划任务失败：{type(exc).__name__}: {exc}")


def emit_board(args, st: dict) -> None:
    out = Path(args.out).resolve()
    atomic_json(out / "status.json", st)
    (out / "status.md").write_text(render_md(st), encoding="utf-8", newline="\n")
    (out / "status.html").write_text(render_html(st), encoding="utf-8", newline="\n")
    job_id = getattr(args, "job_id", "stage8_mt3_continue")
    if not job_id:
        return
    try:
        import jobstatus
        target = jobstatus.job_dir(job_id) / "status.json"
        payload = {
            "id": job_id,
            "title": "Stage 8 Phase A · M-T3 continuation",
            "state": "done" if st["state"] == "done" else "running",
            "step": f"{st['done']}/{st['total']} 组完成；target tol {st['target_tol']:g}",
            "done": st["done"],
            "total": st["total"],
            "pid": os.getpid(),
            "started_at": st["started_at"],
            "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "eta_seconds": None,
            "relaunch": f'pythonw -X utf8 "{Path(__file__).resolve()}" --resume',
            "log": str(out / "status.md"),
            "tail": [f"G{t['group']}: {t['state']} EM={t['total_em']} "
                     f"step={t['last_step']}" for t in st["tasks"]],
            "meta": {
                "边界": st["scope"],
                "看板": str(out / "status.html"),
                "目标": f"step<{st['target_tol']:g}",
            },
        }
        atomic_json(target, payload)
    except Exception as exc:  # noqa: BLE001
        print(f"jobstatus 写入失败：{type(exc).__name__}: {exc}")


def aggregate(args) -> None:
    out = Path(args.out).resolve()
    merged = {"config": {
        "model": MODEL, "target_tol": float(args.tol),
        "max_add_em": int(args.max_add_em), "fit_only": True,
        "n_x": 81, "n_draws": 50, "seed": 0,
        "p_between_neutral": True,
    }, "groups": {}}
    for g in GROUPS:
        r = read_json(result_path(out, g))
        if r:
            merged["groups"][str(g)] = r
    atomic_json(out / "continuation_results.json", merged)
    lines = [
        "# Stage 8 Phase A · M-T3 continuation", "",
        f"- 生成时间：{now()}",
        f"- 目标：追加 EM 至 `step < {float(args.tol):g}`，最多 {args.max_add_em} 轮",
        "- 边界：仅 M-T3；M-T1、LOO、ELPD、PPC 均未运行", "",
        "| 组 | 人数 | 总EM | last step | converged | 官方 min eig | lik-only min eig |",
        "|---|---:|---:|---:|---|---:|---:|",
    ]
    for g in GROUPS:
        r = merged["groups"].get(str(g), {})
        fit = r.get("fit") or {}
        hist = fit.get("history") or []
        hy = r.get("hyper") or {}
        lo = r.get("hyper_likelihood_only") or {}
        lines.append(
            f"| G{g} | {r.get('n_subjects', '—')} | {fit.get('n_em_used', '—')} | "
            f"{hist[-1].get('step', '—') if hist else '—'} | {r.get('converged', '—')} | "
            f"{min(hy.get('eigval') or [float('nan')]):.6g} | "
            f"{lo.get('min_eigval', float('nan')):.6g} |")
    (out / "continuation_summary.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def parent_main(args) -> int:
    global _parent_lock
    out = Path(args.out).resolve()
    base = Path(args.base_out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    _parent_lock = acquire_lock(out / ".parent.lock", "parent")
    if _parent_lock is None:
        print(f"[{now()}] continuation parent 已有实例，退出")
        return 0
    write_process_record(out / "orchestrator.json", "parent")
    people = load_participants(base)
    started_at = now()
    if args.plan_only:
        plan = {"generated_at": now(), "state": "planned", "groups": {}}
        for g in GROUPS:
            files = files_for_group(people, g)
            result, _, base_sha = load_base_fit(base, g)
            _, subs = build_subjects(files)
            plan["groups"][str(g)] = {
                "n_subjects": len(subs),
                "k": int(result["fit"]["k"]),
                "base_n_em": int(result["fit"]["n_em_used"]),
                "base_last_step": result["fit"]["history"][-1]["step"],
                "base_sha256": base_sha,
                "max_add_em": int(args.max_add_em),
                "target_tol": float(args.tol),
            }
            print(f"[plan] G{g}: {len(subs)} 人、k={result['fit']['k']}、"
                  f"base EM={result['fit']['n_em_used']}、"
                  f"last step={result['fit']['history'][-1]['step']:.6g}")
        atomic_json(out / "continuation_plan.json", plan)
        print(f"[{now()}] plan-only 通过；未启动拟合")
        return 0
    procs: dict[int, subprocess.Popen] = {}
    adopted: dict[int, dict] = {}
    log_handles = []
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        for g in GROUPS:
            tdir = task_dir(out, g)
            tdir.mkdir(parents=True, exist_ok=True)
            rec = record_alive(tdir / "worker.json", "worker", g)
            if rec and not result_path(out, g).is_file():
                adopted[g] = rec
                print(f"[{now()}] 接管仍在运行的 G{g} worker PID={rec['pid']}")
                continue
            if result_path(out, g).is_file():
                continue
            log = out / "logs" / f"g{g}_{MODEL}.log"
            log.parent.mkdir(parents=True, exist_ok=True)
            fh = log.open("a", encoding="utf-8", newline="\n")
            log_handles.append(fh)
            cmd = build_worker_command(args, g)
            fh.write(f"\n$ {' '.join(cmd)}\n")
            fh.flush()
            procs[g] = subprocess.Popen(
                cmd, cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT,
                creationflags=flags)

        while True:
            st = parent_status(args, started_at, procs, adopted)
            emit_board(args, st)
            print(render_md(st), flush=True)
            pending_proc = [g for g, p in procs.items() if p.poll() is None]
            pending_adopt = [
                g for g in adopted
                if record_alive(task_dir(out, g) / "worker.json", "worker", g)
            ]
            if not pending_proc and not pending_adopt:
                break
            time.sleep(float(args.poll_seconds))

        st = parent_status(args, started_at, procs, adopted)
        emit_board(args, st)
        if any(not result_path(out, g).is_file() for g in GROUPS):
            print(f"[{now()}] continuation 未全部产出结果；留给下一次计划任务 resume")
            return 1
        aggregate(args)
        st["state"] = "done"
        emit_board(args, st)
        disable_scheduled_task(args.task_name)
        print(f"[{now()}] 四个 M-T3 continuation 已全部产出结果")
        return 0
    finally:
        for fh in log_handles:
            fh.close()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Stage 8 Phase A M-T3 continuation")
    ap.add_argument("--base-out", type=Path, default=BASE_OUT)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--max-add-em", type=int, default=96)
    ap.add_argument("--tol", type=float, default=1e-4)
    ap.add_argument("--poll-seconds", type=float, default=30)
    ap.add_argument("--job-id", default="stage8_mt3_continue")
    ap.add_argument("--task-name", default=None)
    ap.add_argument("--plan-only", action="store_true")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--group", type=int, choices=GROUPS, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)
    out = Path(args.out).resolve()
    setup_hidden_stdout(out, "parent.log" if not args.worker else f"worker_g{args.group}.log")
    if args.worker:
        if args.group is None:
            raise SystemExit("--worker 需要 --group")
        return worker_main(args)
    return parent_main(args)


if __name__ == "__main__":
    raise SystemExit(main())
