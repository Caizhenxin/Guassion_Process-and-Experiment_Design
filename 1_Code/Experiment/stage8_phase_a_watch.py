#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Stage 8 Phase A 的独立看板与掉线自愈器。

Phase A 不是旧 Stage 8 完整比较：它只对 29 人做 M-T1/M-T3 fit-only，
没有 PSIS-LOO、ELPD 或 PPC。因此旧 `stage8_watch.py` 不能直接复用。

本工具只做三件事：

1. 从 group JSON 读真实完成进度与 Hessian 门控指标；
2. 从主控 PID 及其 Python 子进程读存活、累计 CPU 和周期 CPU 增量；
3. 主控真的消失且尚未完成时，按冷却时间调用带 `--resume` 的 launcher。

日志只在模型开始/结束时写入，所以“日志很久没更新”不能判死；是否仍计算以
worker 存活和 CPU 增量为准。
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DEFAULT_OUT = ROOT / "2_Data" / "Real_Data" / "New_Design" / "_pipeline" / "stage8_phase_a"
DEFAULT_PID_FILE = DEFAULT_OUT / "orchestrator.json"
DEFAULT_RELAUNCH = HERE / "_stage8_phase_a_launch.cmd"

MODELS = ("M-T1", "M-T3")
MODEL_CN = {
    "M-T1": "M-T1 · ρ 自由的识别性诊断",
    "M-T3": "M-T3 · ρ 固定的主参数模型",
}
STATE_ICON = {
    "done": "✅",
    "running": "⏳",
    "waiting": "⬜",
    "failed": "❌",
    "stopped": "⛔",
}
STATE_COLOR = {
    "done": "#1a7f37",
    "running": "#9a6700",
    "waiting": "#57606a",
    "failed": "#cf222e",
    "stopped": "#cf222e",
}
_watch_lock = None


def now_dt() -> datetime:
    return datetime.now().astimezone()


def now_text() -> str:
    return now_dt().strftime("%Y-%m-%d %H:%M:%S")


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def acquire_watch_lock(out_dir: Path):
    """Keep exactly one dashboard writer; Windows releases it on process death."""
    global _watch_lock
    fh = (out_dir / ".watcher.lock").open("a+b")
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
    _watch_lock = fh
    return fh


def release_watch_lock() -> None:
    global _watch_lock
    if _watch_lock is None:
        return
    try:
        import msvcrt
        _watch_lock.seek(0)
        msvcrt.locking(_watch_lock.fileno(), msvcrt.LK_UNLCK, 1)
    except OSError:
        pass
    _watch_lock.close()
    _watch_lock = None


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def parse_time(value: str | None) -> datetime | None:
    if not value:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S%z"):
        try:
            return datetime.strptime(value, fmt).astimezone()
        except ValueError:
            continue
    return None


def duration(seconds: float | None) -> str:
    if seconds is None or seconds < 0:
        return "—"
    seconds = int(seconds)
    days, rem = divmod(seconds, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, sec = divmod(rem, 60)
    if days:
        return f"{days} d {hours:02d} h {minutes:02d} min"
    if hours:
        return f"{hours} h {minutes:02d} min"
    if minutes:
        return f"{minutes} min {sec:02d} s"
    return f"{sec} s"


def fmt_num(value, digits: int = 3) -> str:
    if value is None:
        return "—"
    try:
        return f"{float(value):.{digits}g}"
    except (TypeError, ValueError):
        return str(value)


def process_info(pid: int | None) -> dict | None:
    if not pid:
        return None
    try:
        p = psutil.Process(int(pid))
        cpu = p.cpu_times()
        with p.oneshot():
            cmdline = p.cmdline()
            return {
                "pid": p.pid,
                "ppid": p.ppid(),
                "name": p.name(),
                "create_time": p.create_time(),
                "cpu_seconds": round(float(cpu.user + cpu.system), 3),
                "rss_mb": round(float(p.memory_info().rss) / 1024 / 1024, 1),
                "cmdline": cmdline,
            }
    except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
        return None


def discover_main(pid_file: Path) -> tuple[dict | None, dict]:
    record = read_json(pid_file)
    pid = record.get("pid")
    info = process_info(pid)
    if info is None:
        return None, record
    expected = record.get("create_time")
    if expected is not None and abs(float(info["create_time"]) - float(expected)) > 3:
        return None, record
    if not any("stage8_phase_a.py" in arg for arg in info.get("cmdline", [])):
        return None, record
    return info, record


def arg_value(cmdline: list[str], flag: str) -> str | None:
    try:
        idx = cmdline.index(flag)
    except ValueError:
        return None
    return cmdline[idx + 1] if idx + 1 < len(cmdline) else None


def child_inventory(main: dict | None) -> tuple[dict[str, dict], list[dict]]:
    """Return (`--out` -> process info, all live python children)."""
    if not main:
        return {}, []
    try:
        parent = psutil.Process(main["pid"])
        raw_children = parent.children(recursive=False)
    except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
        return {}, []
    by_out: dict[str, dict] = {}
    children: list[dict] = []
    for child in raw_children:
        try:
            if child.name().lower() not in {"python.exe", "python", "pythonw.exe"}:
                continue
            info = process_info(child.pid)
        except (psutil.NoSuchProcess, psutil.AccessDenied, OSError):
            continue
        if not info:
            continue
        children.append(info)
        out = arg_value(info.get("cmdline", []), "--out")
        if out:
            by_out[str(Path(out).resolve()).lower()] = info
    return by_out, children


def read_tail(path: Path, keep: int = 8) -> list[str]:
    try:
        rows = [ln.rstrip() for ln in path.read_text(
            encoding="utf-8", errors="replace").splitlines() if ln.strip()]
    except OSError:
        return []
    return rows[-keep:]


def last_meaningful(rows: list[str]) -> str:
    for row in reversed(rows):
        text = row.strip()
        if not text or set(text) <= {"=", "-"}:
            continue
        return text
    return ""


def parse_estimate(log_path: Path) -> float | None:
    text = "\n".join(read_tail(log_path, keep=40))
    m = re.search(r"合计\s*≈\s*\*\*([\d.]+)\s*h\*\*", text)
    if m:
        return float(m.group(1)) * 3600
    m = re.search(r"合计\s*≈\s*\*\*([\d.]+)\s*min\*\*", text)
    if m:
        return float(m.group(1)) * 60
    return None


def metrics_from_result(path: Path, model: str) -> dict:
    obj = read_json(path)
    result = ((obj.get("results") or {}).get(model) or {})
    fit = result.get("fit") or {}
    hyper = result.get("hyper") or {}
    eig = hyper.get("eigval") or []
    eig = [float(x) for x in eig if x is not None]
    n_flipped = hyper.get("n_flipped")
    hessian_ok = None
    if n_flipped is not None and eig:
        hessian_ok = int(n_flipped) == 0 and min(eig) > 0
    return {
        "n_em_used": fit.get("n_em_used"),
        "n_flipped": n_flipped,
        "eig_min": min(eig) if eig else None,
        "eig_max": max(eig) if eig else None,
        "max_abs_theta": hyper.get("max_abs_theta"),
        "hessian_ok": hessian_ok,
        "result_seconds": result.get("seconds"),
    }


def task_output_dir(out_dir: Path, task: dict) -> Path:
    if task.get("out"):
        return Path(task["out"])
    return out_dir / "tasks" / str(task["id"])


def build_task_view(task: dict, out_dir: Path, workers_by_out: dict[str, dict],
                    main_alive: bool, state: dict) -> tuple[dict, float | None]:
    task_out = task_output_dir(out_dir, task)
    result_path = task_out / f"stage8_group_{task['group']}.json"
    checkpoint = task_out / f"stage8_model_g{task['group']}_{task['model']}.json"
    log_path = Path(task.get("log") or out_dir / "logs" / f"{task['id']}.log")
    worker = workers_by_out.get(str(task_out.resolve()).lower())
    if not worker and task.get("pid"):
        candidate = process_info(int(task["pid"]))
        if candidate and any("stage8_run.py" in arg for arg in candidate.get("cmdline", [])):
            worker = candidate

    metrics = metrics_from_result(result_path, task["model"]) if result_path.is_file() else {}
    if result_path.is_file():
        status = "done"
    elif task.get("state") == "failed":
        status = "failed"
    elif worker:
        status = "running"
    elif main_alive:
        status = "waiting"
    else:
        status = "stopped"

    log_tail = read_tail(log_path, keep=8)
    log_mtime = None
    log_age = None
    try:
        mtime = log_path.stat().st_mtime
        log_mtime = datetime.fromtimestamp(mtime).astimezone().strftime("%H:%M:%S")
        log_age = max(0.0, time.time() - mtime)
    except OSError:
        pass

    cpu_total = worker.get("cpu_seconds") if worker else None
    prev_cpu = (state.get("task_cpu") or {}).get(str(task["id"]))
    cpu_delta = None
    if cpu_total is not None and prev_cpu is not None:
        cpu_delta = max(0.0, float(cpu_total) - float(prev_cpu))

    view = {
        "id": task["id"],
        "group": int(task["group"]),
        "model": task["model"],
        "n_subjects": int(task.get("n_subjects") or 0),
        "state": status,
        "returncode": task.get("returncode"),
        "seconds": task.get("seconds"),
        "started_at": task.get("started_at"),
        "finished_at": task.get("finished_at"),
        "log": str(log_path),
        "out": str(task_out),
        "result_file": str(result_path),
        "checkpoint": checkpoint.is_file(),
        "estimate_seconds": parse_estimate(log_path),
        "log_tail": log_tail,
        "last_log": last_meaningful(log_tail),
        "log_mtime": log_mtime,
        "log_age_seconds": log_age,
        "warning": any(("RuntimeWarning" in x or "Traceback" in x or "ERROR" in x)
                       for x in log_tail),
        "worker": worker,
        "cpu_total": cpu_total,
        "cpu_delta": cpu_delta,
        **metrics,
    }
    return view, cpu_total


def find_phase_results(out_dir: Path) -> bool:
    for name in ("phase_a_results.json", "phase_a_summary.md"):
        if (out_dir / name).is_file():
            return True
    return False


def build_snapshot(out_dir: Path, source: dict, main: dict | None,
                   children: list[dict], workers_by_out: dict[str, dict],
                   state: dict, restart_mode: str | None = None) -> dict:
    tasks = source.get("tasks") or []
    task_views = []
    task_cpu: dict[str, float] = {}
    for task in tasks:
        view, cpu = build_task_view(task, out_dir, workers_by_out,
                                    main is not None, state)
        task_views.append(view)
        if cpu is not None:
            task_cpu[str(view["id"])] = float(cpu)

    done = sum(v["state"] == "done" for v in task_views)
    failed = sum(v["state"] == "failed" for v in task_views)
    running = sum(v["state"] == "running" for v in task_views)
    total = len(task_views)
    phase_results = find_phase_results(out_dir)
    complete = phase_results and done == total and total > 0

    first_seen = parse_time(state.get("first_seen_at")) or parse_time(source.get("started_at"))
    if first_seen is None:
        first_seen = now_dt()
    elapsed = (now_dt() - first_seen).total_seconds()

    remaining_est = []
    for view in task_views:
        if view["state"] == "done" or view["estimate_seconds"] is None:
            continue
        started = parse_time(view.get("started_at"))
        used = (now_dt() - started).total_seconds() if started else 0.0
        remaining_est.append(max(0.0, float(view["estimate_seconds"]) - used))
    eta = max(remaining_est) if remaining_est else (0.0 if complete else None)

    if complete:
        overall = "done"
        headline = "全部 8 个 group×model 任务已完成"
    elif main is not None:
        overall = "running"
        headline = f"运行中：{done}/{total} 完成，{running} 个 worker 正在计算"
    elif restart_mode == "restarting":
        overall = "restarting"
        headline = "主控刚被检测为掉线，正在自动 resume"
    else:
        overall = "stalled"
        headline = "主控不在，任务尚未完成"

    global_tail = []
    for view in task_views:
        line = view.get("last_log")
        if line:
            global_tail.append(f"{view['id']}: {line}")
    global_tail = global_tail[-8:]

    snapshot = {
        "generated_at": now_text(),
        "generated_epoch": time.time(),
        "state": overall,
        "headline": headline,
        "phase": "Stage 8 Phase A",
        "scope": "29 人 · M-T1/M-T3 fit-only · LOO/ELPD/PPC 未运行",
        "n_subjects": int(source.get("n_subjects") or 29),
        "groups": source.get("groups") or {},
        "started_at": first_seen.strftime("%Y-%m-%d %H:%M:%S"),
        "elapsed_seconds": elapsed,
        "eta_seconds": eta,
        "done": done,
        "failed": failed,
        "running": running,
        "total": total,
        "progress": done / total if total else 0.0,
        "phase_results": phase_results,
        "source_state": source.get("state"),
        "main": main,
        "main_alive": main is not None,
        "children": children,
        "worker_count": len(children),
        "tasks": sorted(task_views, key=lambda x: (x["group"], x["model"])),
        "tail": global_tail,
        "restarts": state.get("restarts") or [],
        "restart_attempts": int(state.get("consecutive_restarts") or 0),
        "next_task_cpu": task_cpu,
    }
    return snapshot


def render_html(st: dict) -> str:
    groups: dict[int, list[dict]] = {}
    for task in st["tasks"]:
        groups.setdefault(task["group"], []).append(task)
    rows = []
    for group in sorted(groups):
        by_model = {x["model"]: x for x in groups[group]}
        cells = []
        for model in MODELS:
            task = by_model.get(model) or {
                "state": "waiting", "n_subjects": 0, "model": model,
                "id": "—", "log_tail": [],
            }
            state = task["state"]
            color = STATE_COLOR[state]
            icon = STATE_ICON[state]
            details = []
            if state == "done":
                h = "正定" if task.get("hessian_ok") else "非正定/待判"
                details += [
                    f"EM {task.get('n_em_used', '—')} 轮 · Hessian {h}",
                    f"n_flipped {task.get('n_flipped', '—')}",
                    f"eig [{fmt_num(task.get('eig_min'))}, {fmt_num(task.get('eig_max'))}]",
                    f"max|θ| {fmt_num(task.get('max_abs_theta'))}",
                    f"耗时 {duration(task.get('seconds') or task.get('result_seconds'))}",
                ]
            elif state == "running":
                worker = task.get("worker") or {}
                cpu_delta = task.get("cpu_delta")
                details += [
                    f"PID {worker.get('pid', '—')} · RSS {worker.get('rss_mb', '—')} MB",
                    f"累计 CPU {duration(task.get('cpu_total'))}",
                    ("本周期 CPU " + (duration(cpu_delta) if cpu_delta is not None
                                        else "基线采样中")),
                    "日志事件 " + html.escape((task.get("last_log") or "—")[-100:]),
                ]
            elif state == "failed":
                details += [f"退出码 {task.get('returncode', '—')}",
                            html.escape((task.get("last_log") or "查看日志")[-100:])]
            elif state == "waiting":
                details += ["等待 worker 启动", f"检查点 {'已有' if task.get('checkpoint') else '无'}"]
            else:
                details += ["主控不在", "等待自动恢复或人工处理"]
            warning = ("<div style='color:#cf222e;font-size:11px;margin-top:5px'>"
                       "日志含 warning/error，需核对；存活判断以进程 CPU 为准</div>"
                       if task.get("warning") else "")
            cells.append(
                f"<td style='border-left:4px solid {color};background:#fff;"
                f"border-radius:9px;padding:10px;vertical-align:top;width:48%'>"
                f"<div style='font-weight:700;color:{color};margin-bottom:5px'>"
                f"{icon} {html.escape(MODEL_CN[model])}</div>"
                f"<div style='font-size:12px;line-height:1.65;color:#57606a'>"
                + "<br>".join(details) + warning + "</div></td>")
        rows.append(
            f"<tr><td style='padding:8px;vertical-align:top;font-weight:700'>"
            f"组 {group}<br><span style='font-size:11px;color:#57606a'>"
            f"{groups[group][0]['n_subjects']} 人</span></td>"
            + "".join(cells) + "</tr>")

    state_color = {
        "done": "#1a7f37", "running": "#9a6700",
        "restarting": "#bc4c00", "stalled": "#cf222e",
    }[st["state"]]
    pct = int(st["progress"] * 100)
    main = st.get("main") or {}
    main_text = (f"PID {main.get('pid')} · 累计 CPU {duration(main.get('cpu_seconds'))}"
                 if st["main_alive"] else "不在")
    beat_text = "监控心跳：本轮已刷新"
    log_tail = html.escape("\n".join(st.get("tail") or [])) or "（暂无日志事件）"
    restart_rows = st.get("restarts") or []
    restart_html = "<br>".join(html.escape(str(x)) for x in restart_rows[-6:]) or "无"
    banner = ""
    if st["state"] == "stalled":
        banner = (
            "<div class='alert'>⛔ 主控和 worker 已不可见。监控器会按冷却/次数限制尝试 "
            "<code>--resume</code>；若反复失败，请查看 <code>watch_events.log</code> "
            "与任务日志。</div>")

    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="15">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Stage 8 Phase A · 运行看板</title>
<style>
 body{{font-family:"Microsoft YaHei",system-ui,sans-serif;margin:0;padding:22px;
      background:#f6f8fa;color:#1f2328}}
 .wrap{{max-width:1180px;margin:0 auto}}
 .card{{background:#fff;border:1px solid #d0d7de;border-radius:14px;padding:18px;
       margin-bottom:14px;box-shadow:0 1px 2px #00000008}}
 h1{{font-size:18px;margin:0 0 6px}} h2{{font-size:15px;margin:0 0 10px}}
 .big{{font-size:25px;font-weight:750;color:{state_color};margin:7px 0}}
 .bar{{height:14px;background:#eaeef2;border-radius:7px;overflow:hidden;margin:12px 0}}
 .bar>div{{height:100%;width:{pct}%;background:{state_color};transition:width .4s}}
 .kv{{font-size:13px;color:#57606a;line-height:1.75}}
 .scope{{background:#fff8c5;border:1px solid #d4a72c;color:#6e4c00;
        border-radius:9px;padding:10px 12px;margin:10px 0;font-size:13px}}
 .alert{{background:#ffebe9;border:1px solid #ff8182;color:#cf222e;
        border-radius:9px;padding:10px 12px;margin:10px 0;font-size:13px}}
 table{{border-collapse:separate;border-spacing:5px;width:100%}}
 .grid{{display:grid;grid-template-columns:repeat(4,minmax(130px,1fr));gap:10px}}
 .stat{{background:#f6f8fa;border:1px solid #d8dee4;border-radius:9px;padding:10px}}
 .stat b{{display:block;font-size:18px;color:#1f2328;margin-top:3px}}
 pre{{background:#0d1117;color:#c9d1d9;padding:12px;border-radius:9px;
      overflow:auto;font-size:12px;line-height:1.55;white-space:pre-wrap}}
 .foot{{font-size:12px;color:#8b949e;text-align:center;margin:14px 0}}
 @media(max-width:820px){{.grid{{grid-template-columns:repeat(2,1fr)}}
  table,tbody,tr,td{{display:block;width:100%!important}}}}
</style></head><body><div class="wrap">
<div class="card">
 <h1>Stage 8 Phase A · 29 人 fit-only</h1>
 <div class="big">{html.escape(st['headline'])}</div>
 <div class="bar"><div></div></div>
 <div class="kv">进度 <b>{st['done']}/{st['total']}</b> · 运行 {st['running']} ·
  失败 {st['failed']} · 预计剩余 <b>{duration(st['eta_seconds'])}</b> ·
  已运行 <b>{duration(st['elapsed_seconds'])}</b></div>
 <div class="kv">主控：{html.escape(main_text)} · Python worker：
  <b>{st['worker_count']}</b> · {html.escape(beat_text)}</div>
 <div class="scope">口径边界：{html.escape(st['scope'])}。本页不会把 Hessian
  完成误写成 ELPD 完成。</div>
 {banner}
</div>

<div class="card">
 <h2>实时摘要</h2>
 <div class="grid">
  <div class="stat">任务完成<b>{st['done']}/{st['total']}</b></div>
  <div class="stat">运行 worker<b>{st['worker_count']}</b></div>
  <div class="stat">自动 resume<b>{st['restart_attempts']} 次</b></div>
  <div class="stat">看板刷新<b>{html.escape(st['generated_at'][11:])}</b></div>
 </div>
</div>

<div class="card">
 <h2>4 组 × 2 模型完成矩阵</h2>
 <table>{''.join(rows)}</table>
 <div class="kv" style="margin-top:10px">完成状态从 <code>stage8_group_*.json</code>
  读取；运行状态从真实 worker 进程读取。日志长期不追加是当前实现的正常现象。</div>
</div>

<div class="card">
 <h2>掉线与恢复</h2>
 <div class="kv">最近自动重启：<br>{restart_html}</div>
 <div class="kv" style="margin-top:8px">恢复命令必须带 <code>--resume</code>；已完成
  group/model 会从检查点复用。</div>
</div>

<div class="card">
 <h2>各任务最近日志事件</h2>
 <pre>{log_tail}</pre>
</div>

<div class="foot">每 15 秒刷新页面 · 快照生成 {html.escape(st['generated_at'])}<br>
由 <code>1_Code/Experiment/stage8_phase_a_watch.py</code> 生成本地静态看板</div>
</div></body></html>"""


def render_md(st: dict) -> str:
    lines = [
        f"# Stage 8 Phase A 进度（{st['generated_at']}）", "",
        f"**{st['headline']}**", "",
        f"- 口径：{st['scope']}",
        f"- 进度：{st['done']}/{st['total']}；运行 worker {st['worker_count']}；"
        f"失败 {st['failed']}",
        f"- 已运行：{duration(st['elapsed_seconds'])}；预计剩余：{duration(st['eta_seconds'])}",
        f"- 主控：{'存活' if st['main_alive'] else '不在'}；"
        f"自动 resume：{st['restart_attempts']} 次",
        "", "| 组 | 人数 | 模型 | 状态 | PID | CPU 累计 | CPU 增量 | "
        "EM | n_flipped | eig_min | max\\|θ\\| |", "|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for task in st["tasks"]:
        worker = task.get("worker") or {}
        lines.append(
            f"| {task['group']} | {task['n_subjects']} | {task['model']} | "
            f"{STATE_ICON[task['state']]} {task['state']} | {worker.get('pid', '—')} | "
            f"{duration(task.get('cpu_total'))} | {duration(task.get('cpu_delta'))} | "
            f"{task.get('n_em_used', '—')} | {task.get('n_flipped', '—')} | "
            f"{fmt_num(task.get('eig_min'))} | {fmt_num(task.get('max_abs_theta'))} |")
    lines += ["", "## 最近日志事件", "", "```"]
    lines += st.get("tail") or ["（暂无）"]
    lines += ["```", ""]
    return "\n".join(lines)


def write_board(out_dir: Path, st: dict, relaunch: Path) -> None:
    atomic_json(out_dir / "watch_status.json", st)
    (out_dir / "status.html").write_text(render_html(st), encoding="utf-8", newline="\n")
    (out_dir / "status.md").write_text(render_md(st), encoding="utf-8", newline="\n")
    atomic_json(out_dir / "watch_meta.json", {
        "generated_at": st["generated_at"],
        "state": st["state"],
        "relaunch": str(relaunch),
        "board": str(out_dir / "status.html"),
    })


def emit_generic(st: dict, job_id: str, out_dir: Path, relaunch: Path) -> Path | None:
    if not job_id:
        return None
    sys.path.insert(0, str(ROOT / "1_Code" / "Tools"))
    import jobstatus  # noqa: E402

    state_map = {
        "done": "done",
        "running": "running",
        "restarting": "running",
        "stalled": "stalled",
    }
    main = st.get("main") or {}
    step = (f"{st['done']}/{st['total']} 完成 · {st['worker_count']} 个 worker 计算中"
            if st["state"] in ("running", "restarting")
            else st["headline"])
    payload = {
        "id": job_id,
        "title": f"Stage 8 Phase A（{st['n_subjects']} 人 fit-only）",
        "state": state_map[st["state"]],
        "step": step,
        "done": st["done"],
        "total": st["total"],
        "pid": main.get("pid"),
        "started_at": st.get("started_at"),
        "updated_at": now_dt().isoformat(timespec="seconds"),
        "eta_seconds": st.get("eta_seconds"),
        "relaunch": str(relaunch),
        "log": str(out_dir / "status.md"),
        "tail": (st.get("tail") or [])[-6:],
        "meta": {
            "口径": "fit-only；LOO/ELPD/PPC 未运行",
            "主控": "存活" if st["main_alive"] else "不在",
            "worker": str(st["worker_count"]),
            "自动 resume": f"{st['restart_attempts']} 次",
            "看板": str(out_dir / "status.html"),
        },
    }
    target = jobstatus.job_dir(job_id) / "status.json"
    atomic_json(target, payload)
    return target


def append_event(out_dir: Path, message: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "watch_events.log"
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"[{now_text()}] {message}\n")
    print(f"[watch] {message}", flush=True)


def launch_resume(relaunch: Path) -> subprocess.Popen | None:
    if not relaunch.is_file():
        return None
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        return subprocess.Popen(
            ["cmd.exe", "/c", str(relaunch)], cwd=str(ROOT),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=flags,
        )
    except OSError:
        return None


def monitor_cycle(args) -> tuple[dict, dict]:
    out_dir = Path(args.out_dir).resolve()
    pid_file = Path(args.pid_file).resolve()
    relaunch = Path(args.relaunch).resolve()
    state_path = out_dir / "watch_state.json"
    state = read_json(state_path)
    source = read_json(out_dir / "status.json")
    if not source:
        append_event(out_dir, "status.json 尚不存在或不可读")

    if not state.get("first_seen_at"):
        state["first_seen_at"] = source.get("started_at") or now_text()

    main, pid_record = discover_main(pid_file)
    workers_by_out, children = child_inventory(main)
    if main is not None:
        state["last_main_pid"] = main["pid"]
        if state.get("last_main_create_time") != main["create_time"]:
            state["last_main_create_time"] = main["create_time"]
        if state.get("last_launch_epoch"):
            if main["create_time"] - float(state["last_launch_epoch"]) > 900:
                state["consecutive_restarts"] = 0

    restart_mode = None
    complete = find_phase_results(out_dir)
    if not complete and main is None and args.auto_resume:
        last_launch = float(state.get("last_launch_epoch") or 0)
        cooling = (time.time() - last_launch) < args.min_gap
        attempts = int(state.get("consecutive_restarts") or 0)
        if cooling:
            restart_mode = "restarting"
        elif attempts >= args.max_restart:
            append_event(out_dir, f"主控不在，但已达到自动 resume 上限 {args.max_restart} 次")
        else:
            proc = launch_resume(relaunch)
            state["last_launch_epoch"] = time.time()
            state["consecutive_restarts"] = attempts + 1
            event = {
                "at": now_text(),
                "launcher_pid": proc.pid if proc else None,
                "attempt": attempts + 1,
            }
            state.setdefault("restarts", []).append(event)
            if proc is None:
                append_event(out_dir, f"自动 resume 失败：launcher 不存在或不能启动 {relaunch}")
            else:
                append_event(out_dir, f"检测到主控不在，已启动 resume（第 {attempts + 1} 次）")
                deadline = time.time() + args.startup_wait
                while time.time() < deadline:
                    time.sleep(1)
                    main, pid_record = discover_main(pid_file)
                    if main is not None:
                        break
                workers_by_out, children = child_inventory(main)
                restart_mode = "restarting" if main is None else None

    snapshot = build_snapshot(out_dir, source, main, children, workers_by_out,
                              state, restart_mode=restart_mode)
    state["task_cpu"] = snapshot.pop("next_task_cpu")
    state["last_snapshot_at"] = snapshot["generated_at"]
    state["last_snapshot_state"] = snapshot["state"]
    atomic_json(state_path, state)
    write_board(out_dir, snapshot, relaunch)
    if args.job_id:
        target = emit_generic(snapshot, args.job_id, out_dir, relaunch)
        if target:
            state["last_jobboard"] = str(target)
    return snapshot, state


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Stage 8 Phase A 看板与掉线自愈")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--pid-file", type=Path, default=DEFAULT_PID_FILE)
    ap.add_argument("--relaunch", type=Path, default=DEFAULT_RELAUNCH)
    ap.add_argument("--job-id", default="stage8_phase_a")
    ap.add_argument("--auto-resume", action="store_true")
    ap.add_argument("--max-restart", type=int, default=5)
    ap.add_argument("--min-gap", type=int, default=300)
    ap.add_argument("--startup-wait", type=int, default=20)
    ap.add_argument("--every", type=int, default=30)
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--is-alive", action="store_true",
                    help="只检查 pid 文件指向的真实 Phase A 主控；存活返回 0")
    args = ap.parse_args(argv)
    args.out_dir = Path(args.out_dir).resolve()
    args.pid_file = Path(args.pid_file).resolve()
    args.relaunch = Path(args.relaunch).resolve()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    if args.is_alive:
        main, _ = discover_main(args.pid_file)
        if main:
            print(f"alive pid={main['pid']} cpu={main['cpu_seconds']}")
            return 0
        print("not alive")
        return 1
    if acquire_watch_lock(args.out_dir) is None:
        print("[watch] 另一个 Phase A 监控器已持有写锁，本进程退出")
        return 0

    if args.once:
        snapshot, _ = monitor_cycle(args)
        print(render_md(snapshot))
        rc = 0 if snapshot["state"] in {"done", "running", "restarting"} else 1
        release_watch_lock()
        return rc

    while True:
        snapshot, _ = monitor_cycle(args)
        print(f"[watch] {snapshot['generated_at']} {snapshot['headline']}；"
              f"{snapshot['done']}/{snapshot['total']}；worker={snapshot['worker_count']}",
              flush=True)
        if snapshot["state"] == "done":
            release_watch_lock()
            return 0
        if snapshot["state"] == "stalled":
            release_watch_lock()
            return 1
        time.sleep(max(5, args.every))


if __name__ == "__main__":
    raise SystemExit(main())
