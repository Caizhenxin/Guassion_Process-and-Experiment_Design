# -*- coding: utf-8 -*-
"""
毕业论文 v5 示意图生成（2026-11-01）
=====================================
只生成两张“概念示意图”，不涉及任何数据计算：
  图3-1  研究框架：四层口径与五项研究的对应关系
  图3-3  两阶段掩蔽扩散模型的证据累积轨迹与似然分区示意

输出目录：3_Figures/Thesis_v5_20261101/
运行：python -X utf8 _make_schematic.py
"""
from __future__ import annotations

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "3_Figures" / "Thesis_v5_20261101"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 300

INK = "#1a1a1a"
GRAY = "#6b6b6b"
LIGHT = "#e8e8e8"
ACCENT = "#8c1d1d"


def box(ax, x, y, w, h, text, fc="white", ec=INK, fs=8.5, bold=False, lw=1.0):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                                linewidth=lw, edgecolor=ec, facecolor=fc))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=INK, fontweight="bold" if bold else "normal", linespacing=1.5)


def arrow(ax, x1, y1, x2, y2, style="-|>", lw=1.0, color=INK, ls="-"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=11,
                                 linewidth=lw, color=color, linestyle=ls, shrinkA=0, shrinkB=0))


# ----------------------------------------------------------------------------
# 图3-1 研究框架
# ----------------------------------------------------------------------------
def fig_framework():
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 68)
    ax.axis("off")

    # 顶层：四层口径
    layers = [
        ("设计层", "反应窗 W 的截断", "研究一（第 4 章）"),
        ("似然层", "遗漏进入似然的方式", "研究二（第 5 章）"),
        ("模型层", "复杂度与可识别性", "研究三、四（第 6–7 章）"),
        ("基准层", "跨研究的可比刻度", "研究五（第 8 章）"),
    ]
    w, gap, y0, h = 18.5, 6.0, 47.0, 13.0
    x = 4.0
    for i, (name, sub, chap) in enumerate(layers):
        box(ax, x, y0, w, h, "", fc="white")
        ax.text(x + w / 2, y0 + h - 3.4, name, ha="center", va="center", fontsize=9.5,
                fontweight="bold", color=INK)
        ax.text(x + w / 2, y0 + h / 2 - 1.0, sub, ha="center", va="center", fontsize=7.6, color=GRAY)
        ax.text(x + w / 2, y0 + 2.6, chap, ha="center", va="center", fontsize=7.4, color=ACCENT)
        if i < 3:
            arrow(ax, x + w + 0.8, y0 + h / 2, x + w + gap - 0.8, y0 + h / 2, lw=1.1)
        x += w + gap

    ax.text(50, 64.6, "逐层锁定测量口径：任何一层未锁住，报出的数字即不可比",
            ha="center", va="center", fontsize=8.2, color=INK)

    # 下层：共同产物
    box(ax, 8.0, 24.5, 84.0, 12.5, "", fc=LIGHT)
    ax.text(50, 33.4, "带口径的 SPE：一个分布 + 一个结构", ha="center", va="center",
            fontsize=9.5, fontweight="bold", color=INK)
    ax.text(50, 28.6, "分布：跨研究基准下的百分位定位　　结构：匹配专属性（判据放松 + 有限辨别力提高）",
            ha="center", va="center", fontsize=7.8, color=INK)

    for xa in (13.25, 37.75, 62.25, 86.75):
        arrow(ax, xa, 46.2, xa, 37.8, lw=1.0, color=GRAY)

    # 底层：方法学主张
    box(ax, 8.0, 8.0, 84.0, 11.0, "", fc="white", ec=ACCENT)
    ax.text(50, 16.2, "方法论主张：可识别性先行（先问“能不能估”，再问“等于多少”）",
            ha="center", va="center", fontsize=8.6, color=ACCENT, fontweight="bold")
    ax.text(50, 11.4, "复杂度由设计分辨率约束，而非由拟合优度裁定；不可裁定本身即为结论",
            ha="center", va="center", fontsize=7.6, color=INK)
    arrow(ax, 50, 24.2, 50, 19.4, lw=1.0, color=GRAY)

    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
    fig.savefig(OUT / "F3-1_framework.png", dpi=300, facecolor="white")
    plt.close(fig)


# ----------------------------------------------------------------------------
# 图3-3 两阶段掩蔽模型
# ----------------------------------------------------------------------------
def fig_twophase():
    import numpy as np

    T = 0.150      # 刺激呈现 150 ms
    MASK = 0.200   # 固定掩蔽 200 ms
    W = 0.800      # 反应窗（deadline = onset + W）
    BOUND = 0.50   # 视作 ±a/2

    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    ax.set_xlim(-0.06, W + 0.08)
    ax.set_ylim(-0.82, 0.62)

    # 分期底色
    ax.axvspan(0, T, color="#f2f2f2", zorder=0)
    ax.axvspan(T, T + MASK, color="#dcdcdc", zorder=0)
    ax.axvspan(T + MASK, W, color="white", zorder=0)

    ax.axhline(BOUND, color=INK, lw=1.2, zorder=2)
    ax.axhline(-BOUND, color=INK, lw=1.2, zorder=2)
    ax.axhline(0, color=GRAY, lw=0.7, ls=":", zorder=2)

    for xv, lab in ((T, "T\n刺激结束"), (T + MASK, "T+200 ms\n掩蔽结束"), (W, "W\n截止（遗漏判据）")):
        ax.axvline(xv, color=ACCENT, lw=0.9, ls="--", zorder=2)
        ax.text(xv, 0.585, lab, ha="center", va="bottom", fontsize=7.2, color=ACCENT, linespacing=1.3)

    # 漂移率分段标注（两段斜率之比即 ρ）
    ax.annotate("", xy=(T, 0.37), xytext=(0.0, 0.37),
                arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.2))
    ax.text(T / 2, 0.395, "drift = v", ha="center", va="bottom", fontsize=8.0, color=GRAY)
    ax.annotate("", xy=(T + 0.30, 0.14), xytext=(T, 0.37),
                arrowprops=dict(arrowstyle="-|>", color=GRAY, lw=1.2))
    ax.text(T + 0.02, 0.20, "drift = ρv", ha="left", va="bottom", fontsize=8.0, color=GRAY)

    # 三条轨迹
    t1 = np.linspace(0, 0.252, 240)
    y1 = BOUND * t1 / 0.252 + 0.020 * np.sin(np.linspace(0, 6.0, t1.size))
    ax.plot(t1, y1, color=ACCENT, lw=1.6, zorder=4)
    ax.plot([0.252], [BOUND], "o", ms=4.5, color=ACCENT, zorder=5)

    t_cross = T + (BOUND - 0.55 * T) / 0.75
    t2 = np.linspace(0, t_cross, 420)
    y2 = -np.where(t2 <= T, 0.55 * t2, 0.55 * T + 0.75 * (t2 - T))
    y2 = y2 + 0.004 * np.sin(np.linspace(0, 9.4, t2.size))
    ax.plot(t2, y2, color=INK, lw=1.4, zorder=4)
    ax.plot([t_cross], [-BOUND], "o", ms=4.5, color=INK, zorder=5)

    t3 = np.linspace(0, W, 480)
    y3 = -0.30 + 0.13 * t3 / W + 0.010 * np.sin(np.linspace(0, 7.0, t3.size))
    ax.plot(t3, y3, color=GRAY, lw=1.2, ls=(0, (4, 2)), zorder=4)
    ax.plot([W], [y3[-1]], "o", ms=4.0, color=GRAY, zorder=5)

    # 图例（手工绘制，置于下半部空白区）
    legend = [(ACCENT, "-", "轨迹①：刺激期内越界（T 之前已作出反应）"),
              (INK, "-", "轨迹②：掩蔽期内越界（错误反应，斜率受 ρ 控制）"),
              (GRAY, (0, (4, 2)), "轨迹③：至 W 仍未越界，记为遗漏（精确似然记录其概率）")]
    for i, (col, ls, txt) in enumerate(legend):
        yy = -0.62 - i * 0.075
        ax.plot([0.0, 0.055], [yy, yy], color=col, lw=1.5, ls=ls)
        ax.text(0.075, yy, txt, fontsize=7.6, color=INK, ha="left", va="center")

    ax.set_xlabel("自刺激 onset 起的时间（s）", fontsize=8.5)
    ax.set_ylabel("累积证据", fontsize=8.5)
    ax.set_yticks([-BOUND, 0, BOUND])
    ax.set_yticklabels(["-a/2", "0", "+a/2"])
    ax.set_xticks([0, T, T + MASK, W])
    ax.set_xticklabels(["0", "T", "T+200 ms", "W"])
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(labelsize=7.6, colors=INK)

    fig.tight_layout()
    fig.savefig(OUT / "F3-3_twophase.png", dpi=300, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    fig_framework()
    fig_twophase()
    for p in sorted(OUT.glob("*.png")):
        print(f"{p.name}  {p.stat().st_size/1024:.0f} KB")
