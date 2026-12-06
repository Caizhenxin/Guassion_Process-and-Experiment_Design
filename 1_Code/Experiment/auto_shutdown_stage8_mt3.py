# -*- coding: utf-8 -*-
"""Keep Windows awake during M-T3 continuation and shut down when it finishes.

Safety rules:

* Never use ``/f``: applications with unsaved work can block shutdown.
* Require all four continuation results plus the aggregate summary.
* A hard deadline may shut down even if unfinished; every EM iteration is checked
  pointed, so no more than the currently running iteration is lost.
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "1_Code" / "Tools"))

DEFAULT_CONT = ROOT / "2_Data" / "Real_Data" / "New_Design" / "_pipeline" / "stage8_phase_a_mt3_continue"
DEFAULT_TASK = "DSH_stage8_auto_shutdown"
ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001
_stdout_handle = None
_lock_handle = None


def now() -> str:
    return datetime.now().astimezone().strftime("%Y-%m-%d %H:%M:%S")


def setup_stdout(out_dir: Path) -> None:
    global _stdout_handle
    if sys.stdout is not None and sys.stderr is not None:
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    _stdout_handle = (out_dir / "auto_shutdown.log").open(
        "a", encoding="utf-8", buffering=1)
    sys.stdout = _stdout_handle
    sys.stderr = _stdout_handle


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def acquire_lock(path: Path):
    global _lock_handle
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
    _lock_handle = fh
    return fh


def keep_system_awake(enabled: bool) -> None:
    if os.name != "nt":
        return
    flags = (ES_CONTINUOUS | ES_SYSTEM_REQUIRED) if enabled else ES_CONTINUOUS
    try:
        ctypes.windll.kernel32.SetThreadExecutionState(flags)
    except Exception:  # noqa: BLE001
        pass


def pid_record_alive(path: Path) -> bool:
    rec = read_json(path)
    try:
        p = psutil.Process(int(rec["pid"]))
        return abs(p.create_time() - float(rec["create_time"])) <= 3
    except (KeyError, TypeError, ValueError, psutil.NoSuchProcess,
            psutil.AccessDenied, OSError):
        return False


def evaluate(cont: Path) -> dict:
    groups = {}
    for g in (1, 2, 3, 4):
        p = cont / "tasks" / f"g{g}_M-T3" / "continuation_result.json"
        obj = read_json(p)
        groups[f"G{g}"] = {
            "result": p.is_file(),
            "converged": bool(obj.get("converged")),
            "em": (obj.get("fit") or {}).get("n_em_used"),
            "step": ((obj.get("fit") or {}).get("history") or [{}])[-1].get("step"),
        }
    aggregate = (cont / "continuation_results.json").is_file()
    status = read_json(cont / "status.json")
    parent_alive = pid_record_alive(cont / "orchestrator.json")
    workers_alive = {
        f"G{g}": pid_record_alive(cont / "tasks" / f"g{g}_M-T3" / "worker.json")
        for g in (1, 2, 3, 4)
    }
    all_results = all(v["result"] for v in groups.values())
    complete = all_results and aggregate and status.get("state") == "done"
    return {
        "checked_at": now(),
        "complete": complete,
        "aggregate": aggregate,
        "status_state": status.get("state"),
        "parent_alive": parent_alive,
        "workers_alive": workers_alive,
        "groups": groups,
    }


def disable_task(name: str) -> None:
    try:
        subprocess.run(
            ["schtasks.exe", "/Change", "/TN", name, "/DISABLE"],
            capture_output=True, check=False, text=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except OSError as exc:
        print(f"{now()} 停用自动关机任务失败：{exc}")


def request_shutdown(args, reason: str, payload: dict) -> int:
    marker = Path(args.cont_out) / "auto_shutdown_requested.json"
    record = {
        **payload,
        "reason": reason,
        "requested_at": now(),
        "shutdown_delay_seconds": int(args.shutdown_delay),
        "cancel_command": "shutdown /a",
    }
    atomic_json(marker, record)
    disable_task(args.task_name)
    keep_system_awake(False)
    cmd = [
        "shutdown.exe", "/s", "/t", str(args.shutdown_delay),
        "/c", f"Stage 8 M-T3 finished ({reason}); shutdown in {args.shutdown_delay}s. Cancel: shutdown /a",
    ]
    print(f"{now()} 请求关机：{reason}；倒计时 {args.shutdown_delay}s")
    proc = subprocess.run(
        cmd, capture_output=True, text=True, check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    print(f"{now()} shutdown exit={proc.returncode} stdout={proc.stdout!r} stderr={proc.stderr!r}")
    return 0 if proc.returncode == 0 else 1


def emit_job(payload: dict, complete: bool, hard_deadline: datetime) -> None:
    try:
        import jobstatus
        target = jobstatus.job_dir("stage8_auto_shutdown") / "status.json"
        job = {
            "id": "stage8_auto_shutdown",
            "title": "Stage 8 · 完成自动关机守护",
            "state": "done" if complete else "running",
            "step": ("已完成，等待关机倒计时" if complete
                     else "保持系统唤醒；等待 M-T3 完成"),
            "done": sum(v["result"] for v in payload["groups"].values()),
            "total": 4,
            "pid": os.getpid(),
            "started_at": payload.get("started_at") or payload["checked_at"],
            "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "eta_seconds": None,
            "relaunch": None,
            "log": str(Path(payload["cont_out"]) / "auto_shutdown.log"),
            "tail": [
                f"G{g}: result={v['result']} converged={v['converged']} "
                f"EM={v['em']} step={v['step']}"
                for g, v in payload["groups"].items()
            ],
            "meta": {
                "硬截止": hard_deadline.strftime("%Y-%m-%d %H:%M:%S"),
                "关机方式": "不强制；5 分钟倒计时；shutdown /a 可取消",
            },
        }
        atomic_json(target, job)
    except Exception as exc:  # noqa: BLE001
        print(f"{now()} jobstatus 写入失败：{exc}")


def parse_deadline(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%d %H:%M:%S").astimezone()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cont-out", type=Path, default=DEFAULT_CONT)
    ap.add_argument("--task-name", default=DEFAULT_TASK)
    ap.add_argument("--poll-seconds", type=int, default=60)
    ap.add_argument("--grace-seconds", type=int, default=120)
    ap.add_argument("--shutdown-delay", type=int, default=300)
    ap.add_argument("--hard-deadline", default="2026-12-03 06:00:00")
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--no-keep-awake", action="store_true")
    args = ap.parse_args(argv)
    cont = Path(args.cont_out).resolve()
    cont.mkdir(parents=True, exist_ok=True)
    setup_stdout(cont)
    hard_deadline = parse_deadline(args.hard_deadline)
    payload = evaluate(cont)
    payload["cont_out"] = str(cont)
    payload["started_at"] = now()
    if args.check_only:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0 if payload["complete"] else 2
    if acquire_lock(cont / ".auto_shutdown.lock") is None:
        print(f"{now()} 已有自动关机守护进程，退出")
        return 0

    marker = cont / "auto_shutdown_requested.json"
    if marker.exists():
        print(f"{now()} 已有关机请求，退出")
        return 0

    print(f"{now()} 自动关机守护启动；完成即关机，硬截止 {hard_deadline:%Y-%m-%d %H:%M:%S}")
    started_at = now()
    while True:
        payload = evaluate(cont)
        payload["cont_out"] = str(cont)
        payload["started_at"] = started_at
        atomic_json(cont / "auto_shutdown_status.json", payload)
        emit_job(payload, payload["complete"], hard_deadline)
        if not args.no_keep_awake:
            keep_system_awake(True)
        print(f"{now()} complete={payload['complete']} "
              f"parent={payload['parent_alive']} workers={payload['workers_alive']}")
        if payload["complete"]:
            if not args.no_keep_awake:
                keep_system_awake(False)
            time.sleep(max(0, args.grace_seconds))
            payload = evaluate(cont)
            payload["cont_out"] = str(cont)
            payload["started_at"] = started_at
            if not payload["complete"]:
                print(f"{now()} 汇总完成后状态发生变化，继续等待")
                continue
            return request_shutdown(args, "all_results_complete", payload)
        if datetime.now().astimezone() >= hard_deadline:
            return request_shutdown(args, "hard_deadline", payload)
        time.sleep(max(10, args.poll_seconds))


if __name__ == "__main__":
    raise SystemExit(main())
