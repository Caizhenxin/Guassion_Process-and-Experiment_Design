# -*- coding: utf-8 -*-
"""Cheap checks for the Stage 8 Phase A dashboard and health logic."""
from __future__ import annotations

import json
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = EXP.parent.parent
sys.path.insert(0, str(EXP))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import stage8_phase_a_watch as W                 # noqa: E402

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
    now = datetime.now().astimezone()
    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        tasks = []
        for group, n_sub in ((1, 8), (2, 6), (3, 8), (4, 7)):
            for model in W.MODELS:
                tid = f"g{group}_{model}"
                task_out = out / "tasks" / tid
                task_out.mkdir(parents=True)
                log = out / "logs" / f"{tid}.log"
                log.parent.mkdir(parents=True, exist_ok=True)
                log.write_text(
                    "组 %d：%d 人\n" % (group, n_sub)
                    + "⇒ 合计 ≈ **4.17 h**\n\n"
                    + f"  [{model}] 开始（{n_sub} 人）…\n",
                    encoding="utf-8")
                tasks.append({
                    "id": tid, "group": group, "model": model, "n_subjects": n_sub,
                    "state": "running", "returncode": None, "seconds": None,
                    "started_at": (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S"),
                    "finished_at": None, "log": str(log), "out": str(task_out),
                })

        result = out / "tasks" / "g1_M-T3" / "stage8_group_1.json"
        result.write_text(json.dumps({
            "results": {
                "M-T3": {
                    "fit": {"n_em_used": 12},
                    "hyper": {"n_flipped": 0, "eigval": [2.72, 4.1],
                              "max_abs_theta": 4.77},
                    "seconds": 102.0,
                }
            }
        }), encoding="utf-8")

        source = {
            "generated_at": now.strftime("%Y-%m-%d %H:%M:%S"),
            "started_at": (now - timedelta(hours=1)).strftime("%Y-%m-%d %H:%M:%S"),
            "state": "running", "n_subjects": 29,
            "groups": {"1": 8, "2": 6, "3": 8, "4": 7},
            "tasks": tasks,
        }
        running_out = str((out / "tasks" / "g1_M-T1").resolve()).lower()
        worker = {
            "pid": 1234, "ppid": 100, "name": "python.exe",
            "create_time": now.timestamp() - 3600, "cpu_seconds": 1800.0,
            "rss_mb": 500.0, "cmdline": ["python", "stage8_run.py", "--out",
                                          str(out / "tasks" / "g1_M-T1")],
        }
        state = {
            "first_seen_at": source["started_at"],
            "task_cpu": {"g1_M-T1": 1700.0},
            "restarts": [],
            "consecutive_restarts": 0,
        }
        snap = W.build_snapshot(
            out, source, {"pid": 100, "cpu_seconds": 3.0}, [worker],
            {running_out: worker}, state)

        by_id = {x["id"]: x for x in snap["tasks"]}
        check("W1 完成状态以 group JSON 为准，而非 source task.state",
              snap["done"] == 1 and by_id["g1_M-T3"]["state"] == "done")
        check("W2 Hessian 指标从结果文件读出",
              by_id["g1_M-T3"]["n_em_used"] == 12
              and by_id["g1_M-T3"]["n_flipped"] == 0
              and abs(by_id["g1_M-T3"]["eig_min"] - 2.72) < 1e-12
              and by_id["g1_M-T3"]["hessian_ok"] is True)
        check("W3 存活 worker 与 CPU 周期增量可见",
              by_id["g1_M-T1"]["state"] == "running"
              and by_id["g1_M-T1"]["worker"]["pid"] == 1234
              and abs(by_id["g1_M-T1"]["cpu_delta"] - 100.0) < 1e-9)
        check("W4 ETA 按并行任务的最长剩余估计计算",
              snap["eta_seconds"] is not None
              and 2.0 * 3600 < snap["eta_seconds"] < 3.3 * 3600,
              str(snap["eta_seconds"]))

        W.write_board(out, snap, out / "launch.cmd")
        html_text = (out / "status.html").read_text(encoding="utf-8")
        md_text = (out / "status.md").read_text(encoding="utf-8")
        check("W5 页面明确标注 fit-only，不伪造 ELPD 结果",
              "LOO/ELPD/PPC 未运行" in html_text and "ELPD −" not in html_text
              and "本周期 CPU" in html_text and "CPU 增量" in md_text)
        check("W6 看板三件套与 watch_status 均落盘",
              all((out / name).is_file() for name in
                  ("status.html", "status.md", "watch_status.json")))
        lock1 = W.acquire_watch_lock(out)
        lock2 = W.acquire_watch_lock(out)
        check("W7 监控器单例锁拒绝并发看板写入",
              lock1 is not None and lock2 is None)
        W.release_watch_lock()

    check("W8 PID 记录可按 create_time 验证当前 Python 进程",
          W.process_info(__import__("os").getpid()) is not None)

    print(f"\n共 {n_ok + len(fails)} 项，未通过 {len(fails)} 项"
          + (f"：{', '.join(fails)}" if fails else "。"))
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
