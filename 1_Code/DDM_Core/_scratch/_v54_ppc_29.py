# -*- coding: utf-8 -*-
"""v5.4 · 29 人 M-T3 条件性 PPC（Laplace 抽样，M-T3 单阶段）。

每组用 continuation_results 的逐被试 mode/cov，调用 stage8.subject_laplace
抽 20 份参数，再用 stage8.ppc_table 生成预测数据并比较分位数/正确率。

产物：
  2_Data/Real_Data/New_Design/_pipeline/v54_29/ppc_29.json
  2_Data/Real_Data/New_Design/_pipeline/v54_29/ppc_29.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(r"D:\GitHub_programe\GitHub\Guassion-Process-Experiment-Design")
sys.path[:0] = [str(REPO / "1_Code" / "DDM_Core"),
                str(REPO / "1_Code" / "Experiment")]

import stage8 as S8  # noqa: E402
import stage8_run as S  # noqa: E402
import hier  # noqa: E402
from mapping import MappingParams  # noqa: E402

PARTS = REPO / "2_Data/Real_Data/New_Design/_pipeline/stage8_phase_a/participants.json"
FITS = REPO / "2_Data/Real_Data/New_Design/_pipeline/stage8_phase_a_mt3_continue/continuation_results.json"
OUT = REPO / "2_Data/Real_Data/New_Design/_pipeline/v54_29"
N_DRAW = 20
STATS = ("rt_p10", "rt_p25", "rt_p50", "rt_p75", "rt_p90", "acc", "omission_rate")


def main():
    parts = json.loads(PARTS.read_text(encoding="utf-8"))
    paths = [Path(p["path"]) for p in parts]
    people, _ = S.collect(paths, None, MappingParams(shape_model="lin"))
    fits = json.loads(FITS.read_text(encoding="utf-8"))
    names = S.WITHIN_FREE_LIN

    by_group = {}
    for p in people:
        by_group.setdefault(int(p["group"]), []).append(p)

    all_res = {}
    for gi, (g, ppl) in enumerate(sorted(by_group.items())):
        r = fits["groups"][str(g)]
        print(f"\n=== 组 {g}：{len(ppl)} 人，{N_DRAW} draws ===", flush=True)
        rows = []
        for i, p in enumerate(ppl):
            try:
                ov = {**p["t0_bounds"]}
                xm = np.asarray(r["fit"]["modes"][i], float)
                lo, hi = hier._bounds_with_rho(names, ov)
                th = hier._from_x(xm, lo, hi)
                p_map = p["p_base"].with_vector(names, th[:len(names)])
                d = S8.subject_laplace(p["tr"], names, p_map, n_draws=N_DRAW,
                                       seed=1000 + i, bounds_override=p["t0_bounds"])
                design = {k: np.asarray(p["tr"][k])
                          for k in ("P", "T", "W", "is_self", "is_match")}
                res = S8.ppc_table(p["tr"], design, d, n_rep_draw=N_DRAW,
                                   seed=1000 + i, with_cells=False)
                obs = {x["stat"]: x for x in res["rows"]}
                row = {"group": g, "subject": p.get("subject"), "n_flipped": int(d.get("n_flipped", 0))}
                for s in STATS:
                    x = obs.get(s, {})
                    row[s + "_obs"] = x.get("obs")
                    row[s + "_pred"] = x.get("mean")
                    row[s + "_diff"] = (x.get("mean") - x.get("obs")
                                        if x.get("mean") is not None and x.get("obs") is not None
                                        else None)
                    row[s + "_p"] = x.get("p_ppc")
                    row[s + "_ok"] = x.get("ok")
                rows.append(row)
                print(f"  被试 {p.get('subject')}  ok={sum(1 for s in STATS if row.get(s+'_ok'))}/{len(STATS)}"
                      f"  flipped={row['n_flipped']}", flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"  被试 {p.get('subject')} FAILED: {e}", flush=True)
                rows.append({"group": g, "subject": p.get("subject"), "error": repr(e)})
        all_res[g] = rows

    (OUT / "ppc_29.json").write_text(json.dumps(all_res, ensure_ascii=False, indent=1),
                                     encoding="utf-8")

    lines = ["# 29 人 M-T3 条件性 PPC（Laplace，20 draws）", ""]
    for g, rows in all_res.items():
        ok_rows = [r for r in rows if "error" not in r]
        lines.append(f"## 组 {g}（n={len(ok_rows)}，失败 {len(rows)-len(ok_rows)}）")
        if not ok_rows:
            lines.append("- 全部失败"); continue
        lines.append("")
        lines.append("| 统计量 | 观测均值 | 预测均值 | 预测−观测 | 平均 p_ppc | 落在带内 |")
        lines.append("|---|---:|---:|---:|---:|---:|")
        for s in STATS:
            obs = np.mean([r[s + "_obs"] for r in ok_rows if r.get(s + "_obs") is not None])
            pred = np.mean([r[s + "_pred"] for r in ok_rows if r.get(s + "_pred") is not None])
            diff = np.mean([r[s + "_diff"] for r in ok_rows if r.get(s + "_diff") is not None])
            pp = np.mean([r[s + "_p"] for r in ok_rows if r.get(s + "_p") is not None])
            ok = np.mean([1.0 if r.get(s + "_ok") else 0.0 for r in ok_rows])
            lines.append(f"| {s} | {obs:.4g} | {pred:.4g} | {diff:+.4g} | {pp:.3f} | {ok*100:.0f}% |")
        lines.append("")
    (OUT / "ppc_29.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\nsaved:", OUT / "ppc_29.json")


if __name__ == "__main__":
    main()
