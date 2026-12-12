# -*- coding: utf-8 -*-
"""整体逻辑链路示意图（答辩/论文用）。

输出：
  3_Figures/_schematic/fig_overall_logic_flow_v1.png
  3_Figures/_schematic/fig_overall_logic_flow_v1.svg

内容全部取自冻结规格书_v1_20260902 + 数字卡 + 论文_整体逻辑v4，没有新数字。
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

# ---------------------------------------------------------------- 环境与字体
REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "3_Figures" / "_schematic"
OUT.mkdir(parents=True, exist_ok=True)

_avail = {f.name for f in fm.fontManager.ttflist}
for _name in ("Microsoft YaHei", "SimHei", "Noto Sans CJK SC", "Source Han Sans SC"):
    if _name in _avail:
        plt.rcParams["font.sans-serif"] = [_name]
        break
else:  # pragma: no cover
    raise SystemExit("没有可用的中文字体")
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["svg.fonttype"] = "path"   # 转曲，换机器不乱

# ---------------------------------------------------------------- 配色
INK = "#1b1b1b"
SUB = "#555555"
C_PROBLEM = ("#e9f0fb", "#2f5d9e")
C_RISK = ("#fdf1e4", "#c2762a")
C_LOOP = ("#e8f5ec", "#2e7d4f")
C_EMP = ("#f1ecf9", "#5b3f8c")
C_GREY = ("#f4f4f4", "#8f8f8f")

FIG_W, FIG_H = 13.2, 8.7
fig = plt.figure(figsize=(FIG_W, FIG_H), dpi=200)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.axis("off")

FS_TITLE, FS_BOX, FS_BODY, FS_SIDE = 15.5, 11.2, 9.6, 9.0


def box(x, y, w, h, title, lines, colors, fs_body=FS_BODY, fs_title=FS_BOX,
        title_ink=None, alpha=1.0, lw=1.3, ls="solid"):
    fc, ec = colors
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.0,rounding_size=1.1",
        linewidth=lw, edgecolor=ec, facecolor=fc, alpha=alpha,
        linestyle=ls, zorder=2))
    ax.text(x + w / 2, y + h - 1.5, title, ha="center", va="top",
            fontsize=fs_title, fontweight="bold",
            color=title_ink or ec, zorder=3)
    if lines:
        ax.text(x + w / 2, y + h - 4.6, "\n".join(lines), ha="center", va="top",
                fontsize=fs_body, color=INK, linespacing=1.55, zorder=3)


def arrow(p1, p2, color="#4a4a4a", lw=1.5, ls="solid", zorder=4):
    ax.add_patch(FancyArrowPatch(
        p1, p2, arrowstyle="-|>", mutation_scale=15, linewidth=lw,
        color=color, linestyle=ls, zorder=zorder,
        shrinkA=1.5, shrinkB=1.5))


# ---------------------------------------------------------------- 图题
fig.text(0.5, 0.978,
         "整体逻辑链路：从「口径」到「结构」",
         ha="center", va="top", fontsize=FS_TITLE, fontweight="bold", color=INK)
fig.text(0.5, 0.9435,
         "先把 SPE 的量级还原成口径的函数，再用一套可检验的模型把结构性成分挑出来",
         ha="center", va="top", fontsize=10.2, color=SUB)

# ---------------------------------------------------------------- ① 问题
box(3, 83.2, 68, 9.2,
    "① 起点：SPE 的量级在文献之间横跨两个数量级",
    ["87 个可用数据集 / 8,634 个单元：95.8% 方向为正，但 5–95% 分位是 0.4–192.1 ms",
     "命题：量级不是被试的属性，而是「口径」的函数（反应窗、遗漏处理、模型复杂度）"],
    C_PROBLEM)

arrow((37, 83.2), (37, 80.3))

# ---------------------------------------------------------------- ② 排雷
RISK_Y, RISK_W = 63.4, 21.6
card_titles = ["① 设计层：反应窗把长尾截掉", "② 似然层：遗漏怎样进模型", "③ 模型层：复杂度超出分辨"]
card_bodies = [
    ["87 人 / 8 组重算", "W 300 → 1500 ms", "ΔRT 由 −3.3 变 +62.6 ms", "超时 86% → 13%"],
    ["遗漏 > 15% 时", "截断 / 删除 两种处理", "让漂移率相差 1.6–3.2", "CI 覆盖 0–28%"],
    ["GP 留一验证 1.232 > 1.135", "参数恢复 0/40", "形状族最大差 8.8 ms", "< 2 SE → 不可裁定"],
]
card_tails = ["→ 口径可以决定结论的符号", "→ 遗漏必须进似然，不能事后删", "→ 模型层面只能降级主张"]
xs = [3.0, 25.2, 47.4]
for x, t, b, tail in zip(xs, card_titles, card_bodies, card_tails):
    box(x, RISK_Y, RISK_W, 16.9, t, b, C_RISK, fs_title=10.4)
    ax.text(x + RISK_W / 2, RISK_Y + 2.6, tail, ha="center", va="center",
            fontsize=8.8, color=C_RISK[1], fontweight="bold", zorder=3)

ax.text(71.5, RISK_Y + 8.5, "三类\n候选\n解释\n被排除", ha="left", va="center",
        fontsize=8.6, color=C_RISK[1], linespacing=1.5, zorder=3)

arrow((37, RISK_Y), (37, 60.6), color="#2e7d4f")

# ---------------------------------------------------------------- ③ 闭环
ax.add_patch(FancyBboxPatch((2.5, 33.4), 69.0, 26.6,
                            boxstyle="round,pad=0.0,rounding_size=1.6",
                            facecolor=C_LOOP[0], edgecolor=C_LOOP[1],
                            linewidth=1.5, zorder=1))
ax.text(4.5, 58.4, "③ 引擎：先让「虚拟被试」闭环，再上真实数据",
        ha="left", va="center", fontsize=11.0, fontweight="bold",
        color=C_LOOP[1], zorder=3)

AX0, AW = 5.0, 28.6
BX0 = 39.9
RW_ = 8.6          # 框高
R1_Y, R2_Y = 47.9, 35.1

box(AX0, R1_Y, AW, RW_, "映射层：五条式子",
    ["条件 → 每试次 (v, a, z, t0)",
     "形状 exp/lin，边界 W0/W1"],
    C_LOOP, fs_title=10.4)

box(BX0, R1_Y, AW, RW_, "生成层：三个时间结构",
    ["M-T3 恒定 / M-T1 阶跃 / M-T2 斜坡",
     "→ 逐试次 RT、正误、遗漏"],
    C_LOOP, fs_title=10.4)

box(BX0, R2_Y, AW, RW_, "估计层：层级似然",
    ["个体参数 + 组水平，lin 8 / exp 10 个自由参数",
     "→ 参数后验与不确定度"],
    C_LOOP, fs_title=10.4)

box(AX0, R2_Y, AW, RW_, "诊断 → 设计",
    ["CRLB 与恢复：β_T 41 人、Δa 661 人/组",
     "4 P × 4 T × 3 W；样本 8 / 55 / 148"],
    C_LOOP, fs_title=10.4)

arrow((AX0 + AW, R1_Y + RW_ / 2), (BX0, R1_Y + RW_ / 2), color=C_LOOP[1])
arrow((BX0 + AW / 2, R1_Y), (BX0 + AW / 2, R2_Y + RW_), color=C_LOOP[1])
arrow((BX0, R2_Y + RW_ / 2), (AX0 + AW, R2_Y + RW_ / 2), color=C_LOOP[1])
arrow((AX0 + AW / 2, R2_Y + RW_), (AX0 + AW / 2, R1_Y), color=C_LOOP[1])
ax.text(AX0 + AW / 2 + 1.6, (R1_Y + R2_Y + RW_) / 2, "回到①",
        ha="left", va="center", fontsize=8.4, color=C_LOOP[1],
        bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none"), zorder=5)

# ---------------------------------------------------------------- ④ 实证
arrow((37, 33.4), (37, 30.4), color="#5b3f8c")
box(3, 16.2, 68, 13.9,
    "④ 锁死口径之后，新设计上读到了什么（研究四：29 人 / 13,541 个响应试次）",
    ["匹配条件：ΔRT +49 ms、ΔACC +9.5 pt；非匹配仅 +13.6 ms / −1.1 pt → SPE 具匹配专属性",
     "机制：Δd′ +0.45（敏感性升）、Δc −0.27（判据变松）；判据通道 Δz_S 四组全为正",
     "（+0.037 / +0.072 / +0.043 / +0.054）；β_S 四组亦为正但只解释方向"],
    C_EMP, fs_title=10.6)

# ---------------------------------------------------------------- ⑤ 定位
arrow((37, 16.2), (37, 13.8), color="#5b3f8c")
box(3, 5.6, 68, 8.0,
    "⑤ 与文献基准比：我们落在什么位置（研究五）",
    ["29 人主分析：ΔRT +32.7 ms 位于第 18.3 百分位｜ΔACC +0.044 位于第 35.2 百分位",
     "→ 只作跨研究定位，不作「成功与否」的判据"],
    C_GREY, fs_title=10.6)

# ---------------------------------------------------------------- 右侧栏
ax.add_patch(FancyBboxPatch((73.8, 49.5), 25.4, 43.7,
                            boxstyle="round,pad=0.0,rounding_size=1.4",
                            facecolor="white", edgecolor="#b9b9b9",
                            linewidth=1.2, zorder=1))
ax.text(86.5, 91.0, "三条不主张", ha="center", va="center",
        fontsize=11.0, fontweight="bold", color="#8f2f2f", zorder=3)
ax.text(75.6, 87.2, "\n".join([
    "① 不主张「练习组间的 SPE 有差异」",
    "   每组仅 6–8 人，β_P 通路不足；",
    "   P 组比较只作趋势，不作确证",
    "",
    "② 不主张「两阶段优于单阶段」",
    "   ρ 在 27/29 人贴界，G2 的",
    "   M-T1 Hessian 仍非正定；不报比较",
    "",
    "③ 不主张「这是最优设计」",
    "   只主张：给定分辨率下信息量最大",
]), ha="left", va="top", fontsize=FS_SIDE, color=INK,
    linespacing=1.62, zorder=3)
ax.text(86.5, 56.0, "——边界先写进正文，结论才守得住——",
        ha="center", va="center", fontsize=8.4, color="#9a9a9a", zorder=3)

ax.add_patch(FancyBboxPatch((73.8, 5.6), 25.4, 41.6,
                            boxstyle="round,pad=0.0,rounding_size=1.4",
                            facecolor=C_GREY[0], edgecolor="#b9b9b9",
                            linewidth=1.2, zorder=1))
ax.text(86.5, 45.0, "被否证的两条支线", ha="center", va="center",
        fontsize=11.0, fontweight="bold", color="#5a5a5a", zorder=3)
ax.text(75.6, 41.2, "\n".join([
    "• Sigmoid + GP 残差",
    "  留一验证 1.232 > 1.135，",
    "  参数恢复 0/40 → 弃用",
    "",
    "• GP + AutoRA 贝叶斯优化",
    "  增益 0.1003 vs 随机 0.0211，",
    "  但候选点全部堆在高不确定",
    "  的角区、彼此不可区分",
    "  → 只作探索参考，不作结论",
]), ha="left", va="top", fontsize=FS_SIDE, color=INK,
    linespacing=1.62, zorder=3)

# ---------------------------------------------------------------- 脚注
fig.text(0.03, 0.022,
         "读法：实线箭头＝论证推进；框内数字全部来自冻结规格书 v1（2026-09-02）与数字卡；"
         "百分位为与 87 个文献数据集的相对位置（描述性，非显著性检验）。",
         ha="left", va="bottom", fontsize=8.2, color="#6a6a6a")

for suffix in ("png", "svg"):
    p = OUT / f"fig_overall_logic_flow_v1.{suffix}"
    fig.savefig(p, dpi=200, facecolor="white")
    print("saved:", p)
