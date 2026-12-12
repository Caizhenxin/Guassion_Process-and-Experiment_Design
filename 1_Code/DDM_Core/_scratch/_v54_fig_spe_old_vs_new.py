# -*- coding: utf-8 -*-
"""v5.5 29 人主分析：旧生成器 / 新模型真值 / 实测分布对照。

数据来源：
- 旧生成器：Generate_Data_v2.4_runner.generate_dataset_s2
- 新模型真值：design_grid.TRUTH_LIN + twophase 仿真
- 实测：stage8_phase_a/participants.json 的 29 人主分析名单

输出：3_Figures/_real_check/fig_spe_old_vs_new_v54.png
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(r"D:\GitHub_programe\GitHub\Guassion-Process-Experiment-Design")
sys.path[:0] = [str(REPO / "1_Code" / "DDM_Core"),
                str(REPO / "1_Code" / "Experiment")]

import design_grid as DG  # noqa: E402
import stage8_run as S  # noqa: E402
import twophase as TP  # noqa: E402
from make_figures import setup_matplotlib  # noqa: E402
from mapping import MappingParams  # noqa: E402

OLD_SCRIPT = REPO / "1_Code" / "Python_for_Generate" / "Py" / "Generate_Data_v2.4_runner.py"
PARTS = (REPO / "2_Data" / "Real_Data" / "New_Design" / "_pipeline" /
         "stage8_phase_a" / "participants.json")
EXTRA = (REPO / "2_Data" / "Real_Data" / "New_Design" / "_pipeline" /
         "v54_29" / "behav_extra_29.json")
OUT = REPO / "3_Figures" / "_real_check" / "fig_spe_old_vs_new_v54.png"


def balanced_design(reps: int = 6) -> dict:
    cells = [
        (is_self, is_match, p, t, w)
        for is_self in (1.0, 0.0)
        for is_match in (1.0, 0.0)
        for p in (0.0, 8.0, 32.0, 120.0)
        for t, w in ((0.100, 0.800), (0.150, 1.200), (0.250, 1.800))
    ]
    grid = np.repeat(np.array(cells, float), reps, axis=0)
    return {
        "P": grid[:, 2],
        "T": grid[:, 3],
        "W": grid[:, 4],
        "is_self": grid[:, 0],
        "is_match": grid[:, 1],
    }


def simulate_truth() -> tuple[np.ndarray, np.ndarray, np.ndarray, float, float]:
    design = balanced_design()
    sim = TP.simulate_step_subject(
        design, DG.TRUTH_LIN, 1.0, np.random.default_rng(11), n_grid=1500
    )
    rt = np.asarray(sim["rt"], float)
    responded = np.asarray(sim["omission"]) == 0
    self_mask = np.asarray(design["is_self"])[responded] == 1
    side = np.asarray(sim["side"])[responded]
    match = np.asarray(design["is_match"])[responded]
    correct = (side == 1) == (match == 1)
    d_rt = np.median(rt[responded][~self_mask]) - np.median(rt[responded][self_mask])
    d_acc = correct[self_mask].mean() - correct[~self_mask].mean()
    return rt[responded], self_mask, correct, float(d_rt * 1000), float(d_acc)


def main() -> None:
    # 旧生成器
    spec = importlib.util.spec_from_file_location("oldgen", OLD_SCRIPT)
    old = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(old)
    df_old, _ = old.generate_dataset_s2(
        n_subjects=8, trials_per_sub=60, seed=42
    )
    rt_old = df_old["RT"].to_numpy(float)
    keep_old = np.isfinite(rt_old)
    df_old = df_old.loc[keep_old].reset_index(drop=True)
    rt_old = rt_old[keep_old]
    self_old = df_old["label"].to_numpy() == "self"
    correct_old = df_old["response"].to_numpy() == 1

    # 新模型真值
    rt_new, self_new, correct_new, d_rt_new, d_acc_new = simulate_truth()

    # 29 人实测
    participants = json.loads(PARTS.read_text(encoding="utf-8"))
    people, _ = S.collect(
        [Path(p["path"]) for p in participants],
        None,
        MappingParams(shape_model="lin"),
    )
    rt_parts, self_parts, correct_parts = [], [], []
    for person in people:
        tr = person["tr"]
        responded = np.asarray(tr["omission"]) == 0
        rt_parts.append(np.asarray(tr["rt"])[responded])
        self_parts.append(np.asarray(tr["is_self"])[responded] == 1)
        side = np.asarray(tr["side"])[responded]
        match = np.asarray(tr["is_match"])[responded]
        correct_parts.append((side == 1) == (match == 1))
    rt_real = np.concatenate(rt_parts)
    self_real = np.concatenate(self_parts)
    correct_real = np.concatenate(correct_parts)

    extra = json.loads(EXTRA.read_text(encoding="utf-8"))
    d_rt_real = float(extra["subject_level_delta_rt_median_mean"])
    d_acc_real = float(extra["subject_delta_acc_mean"])

    # 旧 / 新真值的池化中位差（统一为他人−自我，正值表示自我更快）
    d_rt_old = (
        np.median(rt_old[~self_old]) - np.median(rt_old[self_old])
    ) * 1000
    d_acc_old = correct_old[self_old].mean() - correct_old[~self_old].mean()

    plt, _ = setup_matplotlib("zh")
    fig, axes = plt.subplots(1, 3, figsize=(15.2, 4.9), sharey=True)
    # 标题中的效应量锁定为论文表 9-3 的登记值；直方图展示对应生成样本/实测数据。
    rows = [
        ("旧版生成器（旧 v2.4）", rt_old, self_old, 221.0, 0.258,
         "表 9-3 登记值"),
        ("新模型真值（TRUTH_LIN）", rt_new, self_new, 8.0, 0.054,
         "表 9-3 登记值"),
        ("本研究主分析（29 人）", rt_real, self_real,
         d_rt_real, d_acc_real, "被试级均值"),
    ]
    bins = np.linspace(0.15, 2.4, 48)
    for ax, (title, rt, self_mask, d_rt, d_acc, d_label) in zip(axes, rows):
        for mask, color, label in (
            (self_mask, "#1f77b4", "self"),
            (~self_mask, "#ff7f0e", "other"),
        ):
            ax.hist(rt[mask], bins=bins, density=True, alpha=0.5,
                    color=color, label=label)
        ax.set_title(
            f"{title}\nΔRT = {d_rt:+.1f} ms（{d_label}），ΔACC = {d_acc:+.3f}",
            fontsize=10,
        )
        ax.set_xlabel("RT（秒）")
        ax.set_xlim(0.15, 2.4)
        ax.legend(fontsize=8, loc="upper right")
    axes[0].set_ylabel("密度")
    fig.suptitle(
        "自我—他人反应时分布与效应量对照（29 人主分析）",
        fontsize=12,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=200, bbox_inches="tight")
    print(f"saved: {OUT}")


if __name__ == "__main__":
    main()
