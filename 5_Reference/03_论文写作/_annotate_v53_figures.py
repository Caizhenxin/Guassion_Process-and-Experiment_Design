# -*- coding: utf-8 -*-
"""为 v5.3 交付件生成仅修改图内文字的派生图。

旧版“三组数据”图依赖已被后续代码改动的仿真流程。为保证论文中的
ΔRT / ΔACC 与 D134 数字锁定表一致，本脚本保留已归档图形的数据区域，
只替换图题与三组说明文字，不重新计算或改动任何数据。
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "3_Figures" / "_real_check" / "fig_spe_old_vs_new.png"
OUT = ROOT / "3_Figures" / "_real_check" / "fig_spe_old_vs_new_v53.png"
FONT_PATH = Path(r"C:\Windows\Fonts\msyh.ttc")


def draw_centered(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
                  font: ImageFont.FreeTypeFont) -> None:
    draw.multiline_text(xy, text, font=font, fill="black", anchor="mm",
                        align="center", spacing=8)


def main() -> None:
    image = Image.open(SRC).convert("RGB")
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.truetype(str(FONT_PATH), 34)
    panel_font = ImageFont.truetype(str(FONT_PATH), 25)

    # 覆盖原图题与三组说明文字，保留全部绘图区、坐标轴和数据。
    draw.rectangle((0, 0, image.width, 62), fill="white")
    panel_boxes = [
        (45, 105, 1010, 240),
        (1030, 105, 1990, 240),
        (2010, 105, 2980, 240),
    ]
    for box in panel_boxes:
        draw.rectangle(box, fill="white")

    draw_centered(draw, (image.width // 2, 30),
                  "三组数据的自我—他人反应时分布与效应量对照", title_font)

    panels = [
        (528, "旧版生成器（单阶段；自我×2.5，他人×0.6）\nΔRT = −221 ms，ΔACC = +0.258"),
        (1510, "新模型真值（线性形状）\nΔRT = −8 ms，ΔACC = +0.054"),
        (2495, "本研究阶段样本（17 人）\nΔRT = −33 ms，ΔACC = +0.067"),
    ]
    for x, text in panels:
        draw_centered(draw, (x, 168), text, panel_font)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    image.save(OUT, dpi=(image.info.get("dpi", (100, 100))[0],
                          image.info.get("dpi", (100, 100))[1]),
               optimize=True)
    print(f"saved: {OUT}")


if __name__ == "__main__":
    main()
