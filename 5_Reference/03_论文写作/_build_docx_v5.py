# -*- coding: utf-8 -*-
"""
Word 论文 v5 生成器（2026-11-01）
=================================
以 v3.1 交付件为格式模板（沿用其 styles/theme/sectPr），只替换 word/document.xml 正文。
内容来源：_v5_正文.md（META + 摘要 + Abstract + 第1–10章 + 参考文献 + 附录 + 致谢）

相对 v4 生成器的改动：
  1) 图号与图题由正文控制（[[FIG:key]] 后紧跟「**图X-Y …**」，图文件只在 FIG_FILES 中登记路径）；
  2) 表题识别：以「表X-Y」开头且下一非空行为表格时，渲染为居中表题；
  3) 公式行（以 $$ 开头）渲染为居中、无首行缩进；
  4) 「注：」行渲染为小五号、无缩进；
  5) 缺图/缺表时写入报告，不静默。

输出：5_Reference/05_交付件/毕业论文_蔡振辛_初稿v5_图版_20261101.docx
依赖：仅标准库。
"""
from __future__ import annotations

import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

import re
import xml.etree.ElementTree as ET
import xml.sax.saxutils as sax
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
TEMPLATE = ROOT / "5_Reference" / "05_交付件" / "毕业论文_蔡振辛_初稿v3.1_图版_20260913.docx"
SRC = BASE / "_v5_正文.md"
V3 = ROOT / "3_Figures" / "Thesis_v3_20260912"
RC = ROOT / "3_Figures" / "_real_check"
V5 = ROOT / "3_Figures" / "Thesis_v5_20261101"
OUT = ROOT / "5_Reference" / "05_交付件" / "毕业论文_蔡振辛_初稿v5_图版_20261101.docx"

BASE_RPR = ('<w:rFonts w:hint="default" w:ascii="Times New Roman" w:hAnsi="Times New Roman"'
            ' w:eastAsia="宋体" w:cs="Times New Roman"/><w:kern w:val="0"/><w:sz w:val="24"/>')

# 图 key -> (目录, 文件名)
FIG_FILES = {
    "framework": (V5, "F3-1_framework.png"),
    "design_space": (V3, "F4-1_design_space.png"),
    "twophase": (V5, "F3-3_twophase.png"),
    "spe_subjects": (V3, "F5-1_spe_subjects.png"),
    "hddm_forest": (V3, "F5-2_hddm_params_forest.png"),
    "omission_delta": (V3, "F6-1_omission_delta.png"),
    "bias_curve": (V3, "F6-4_omission_bias_curve.png"),
    "recovery_scatter": (V3, "F6-3_param_recovery_scatter.png"),
    "recovery_coverage": (V3, "F6-5_recovery_coverage.png"),
    "convergence": (V3, "F6-6_convergence.png"),
    "refit": (V3, "F6-7_refit_comparison.png"),
    "opn": (V3, "F6-2_opn.png"),
    "insample": (V3, "F7-1_insample.png"),
    "locv": (V3, "F7-2_locv.png"),
    "model_comparison": (V3, "F7-3_model_comparison.png"),
    "ppc_interval": (V3, "F7-4_ppc_interval.png"),
    "ppc_coverage": (V3, "F7-5_ppc_coverage.png"),
    "ppc_qp": (V3, "F7-6_ppc_qp.png"),
    "candidates": (V3, "F7-7_candidates.png"),
    "spe_channels": (RC, "fig_spe_channels.png"),
    "spe_interaction": (RC, "fig_spe_interaction.png"),
    "spe_baseline": (RC, "fig_spe_baseline.png"),
    "old_vs_new": (RC, "fig_spe_old_vs_new_v53.png"),
    "sliding_window": (V3, "F8-1_sliding_window.png"),
    "stimcoding_crf": (V3, "F8-2_stimcoding_crf.png"),
    "crf_overlay": (V3, "F8-3_crf_overlay.png"),
}


def esc(t):
    return sax.escape(t)


def runs_from_inline(text, color=None):
    out = []
    for tk in re.split(r"(\*\*.+?\*\*|(?<![A-Za-z0-9])\*[^*\n]+\*(?![A-Za-z0-9])|`[^`]+`)", text):
        if not tk:
            continue
        if tk.startswith("**") and tk.endswith("**"):
            out.append(("<w:b/>", tk[2:-2]))
        elif tk.startswith("*") and tk.endswith("*"):
            out.append(("<w:i/>", tk[1:-1]))
        elif tk.startswith("`") and tk.endswith("`"):
            out.append(("<w:rFonts w:ascii='Consolas' w:hAnsi='Consolas'/>", tk[1:-1]))
        else:
            out.append(("", tk))
    xml = ""
    for fmt, seg in out:
        rpr = "<w:rPr>" + BASE_RPR + fmt + ("<w:color w:val='C00000'/>" if color else "") + "</w:rPr>"
        xml += "<w:r>%s<w:t xml:space='preserve'>%s</w:t></w:r>" % (rpr, esc(seg))
    return xml


def para(text, style=None, color=None, align=None, size_half=None, font_east=None,
         indent=True, line_400=True, hang=False):
    ppr = "<w:pPr>"
    if style:
        ppr += "<w:pStyle w:val='%s'/>" % style
    if line_400:
        ppr += '<w:widowControl/><w:spacing w:line="400" w:lineRule="exact"/>'
    if hang:
        ppr += '<w:ind w:left="480" w:hanging="480"/>'
    elif indent and not align:
        ppr += '<w:ind w:firstLine="480" w:firstLineChars="200"/>'
    if align:
        ppr += "<w:jc w:val='%s'/>" % align
    ppr += "</w:pPr>"
    if size_half or font_east:
        rpr = BASE_RPR + ('<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (size_half, size_half) if size_half else "") \
              + ('<w:eastAsia w:val="%s"/>' % font_east if font_east else "") \
              + ("<w:color w:val='C00000'/>" if color else "")
        return "<w:p>%s<w:r><w:rPr>%s</w:rPr><w:t xml:space='preserve'>%s</w:t></w:r></w:p>" % (ppr, rpr, esc(text))
    return "<w:p>%s%s</w:p>" % (ppr, runs_from_inline(text, color=color))


def heading(text, level):
    style = {1: "2", 2: "3", 3: "4", 4: "4"}[level]
    sp = {"1": '<w:spacing w:before="312" w:after="312"/>',
          "2": '<w:spacing w:before="156" w:after="156"/>',
          "3": '<w:spacing w:before="120" w:after="120"/>',
          "4": '<w:spacing w:before="120" w:after="120"/>'}[str(level)]
    runrpr = ('<w:rPr><w:rFonts w:hint="default" w:ascii="Times New Roman"'
              ' w:hAnsi="Times New Roman" w:cs="Times New Roman"/></w:rPr>')
    return ("<w:p><w:pPr><w:pStyle w:val='%s'/>%s<w:outlineLvl w:val='%d'/></w:pPr>"
            "<w:r>%s<w:t xml:space='preserve'>%s</w:t></w:r></w:p>"
            % (style, sp, level - 1, runrpr, esc(re.sub(r"\*\*|`", "", text))))


def pagebreak():
    return "<w:p><w:r><w:br w:type='page'/></w:r></w:p>"


def toc_field():
    return ('<w:p><w:pPr><w:pStyle w:val="2"/></w:pPr>'
            '<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            '<w:r><w:t>（目录：请全选文档后按 F9 更新域）</w:t></w:r>'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(26)
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def image_para(path, rid, docid, target_w=4700000):
    w, h = png_size(path)
    cx = int(target_w)
    cy = int(cx * h / max(w, 1))
    return (
        '<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:line="360" w:lineRule="auto"/></w:pPr>'
        '<w:r><w:drawing>'
        '<wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
        'distT="0" distB="0" distL="0" distR="0">'
        '<wp:extent cx="%d" cy="%d"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
        '<wp:docPr id="%d" name="fig%d"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks '
        'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
        '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<pic:nvPicPr><pic:cNvPr id="%d" name="fig%d"/><pic:cNvPicPr/></pic:nvPicPr>'
        '<pic:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
        '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
    ) % (cx, cy, docid, docid, docid, docid, rid, cx, cy)


MEDIA: list[tuple[str, bytes]] = []
NEXT_RID = [1]
REPORT: list[str] = []


def fig_block(fig_key: str) -> str:
    meta = FIG_FILES.get(fig_key)
    if meta is None:
        REPORT.append(f"⚠️ 未登记的图 key：{fig_key}")
        return para(f"[[缺图 {fig_key}]]", align="center")
    d, fname = meta
    path = d / fname
    if not path.exists():
        REPORT.append(f"⚠️ 缺文件：{path}")
        return para(f"[[缺图 {fig_key}]]", align="center")
    idx = NEXT_RID[0]
    NEXT_RID[0] += 1
    rid = "rIdThesisV5_%d" % idx
    MEDIA.append(("word/media/thesis_v5_fig_%d.png" % idx, path.read_bytes()))
    REPORT.append(f"已插入 {fig_key}")
    return image_para(str(path), rid, 9000 + idx)


def table_xml(rows):
    rows = [r for r in rows if not all(set(c) <= set("-: ") for c in r)]
    ncol = max((len(r) for r in rows), default=1)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    # 版心宽度 = 11906 − 2 × 1800 = 8306 twips（A4，左右各 3.17 cm）
    TEXT_W = 8306
    # 按各列最长内容分配宽度，避免附录中的长路径列被挤成逐字换行。
    max_chars = []
    for ci in range(ncol):
        max_chars.append(max((len(r[ci]) for r in rows), default=1))
    weights = [max(3, min(50, mc)) ** 0.65 for mc in max_chars]
    min_col = 560
    remaining = max(0, TEXT_W - min_col * ncol)
    total_weight = sum(weights) or 1.0
    colw = [min_col + int(remaining * w / total_weight) for w in weights]
    colw[-1] += TEXT_W - sum(colw)
    tbl = ["<w:tbl><w:tblPr><w:tblStyle w:val='16'/>"
           "<w:tblW w:w='8306' w:type='dxa'/><w:tblLayout w:type='fixed'/>"
           "<w:tblCellMar><w:top w:w='85' w:type='dxa'/><w:left w:w='110' w:type='dxa'/>"
           "<w:bottom w:w='85' w:type='dxa'/><w:right w:w='110' w:type='dxa'/></w:tblCellMar></w:tblPr>"
           "<w:tblGrid>" + "".join("<w:gridCol w:w='%d'/>" % w for w in colw)
           + "</w:tblGrid>"]
    for ri, r in enumerate(rows):
        tr_pr = "<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>" if ri == 0 else "<w:trPr><w:cantSplit/></w:trPr>"
        tbl.append("<w:tr>" + tr_pr)
        for ci, c in enumerate(r):
            run = "<w:rPr><w:b/></w:rPr>" if ri == 0 else ""
            tbl.append("<w:tc><w:tcPr><w:tcW w:w='%d' w:type='dxa'/><w:vAlign w:val='center'/></w:tcPr><w:p>"
                       "<w:r>%s<w:t xml:space='preserve'>%s</w:t></w:r></w:p></w:tc>" % (colw[ci], run, esc(c)))
        tbl.append("</w:tr>")
    tbl.append("</w:tbl>")
    return "".join(tbl)


CAP_RE = re.compile(r"^表\s*[A-D]?\d+[-－]\d+\s")


def md_to_xml(lines):
    out, i = [], 0
    in_refs = False
    while i < len(lines):
        s = lines[i].rstrip("\n").strip()
        if not s or s == "---":
            i += 1
            continue
        m = re.match(r"^\[\[FIG:([a-z0-9_]+)\]\]", s)
        if m:
            out.append(fig_block(m.group(1)))
            i += 1
            continue
        if s.startswith("$$"):
            txt = s.lstrip("$").strip()
            out.append(para(txt, align="center", indent=False))
            i += 1
            continue
        if s.startswith("#"):
            lvl = len(s) - len(s.lstrip("#"))
            title = s.lstrip("#").strip()
            if lvl == 1:
                in_refs = title == "参考文献"
            out.append(heading(title, min(lvl, 4)))
            i += 1
            continue
        # 表题：以“表X-Y”开头，且下一非空行为表格
        if CAP_RE.match(s) and not s.startswith("|"):
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip().startswith("|"):
                out.append(para(s, align="center", indent=False, size_half=21, line_400=False))
                i += 1
                continue
        if s.startswith("|"):
            rows = []
            while i < len(lines):
                cur = lines[i].strip()
                if cur.startswith("|"):
                    rows.append([c.strip() for c in cur.strip("|").split("|")])
                    i += 1
                    continue
                if not cur and i + 1 < len(lines) and lines[i + 1].strip().startswith("|"):
                    i += 1
                    continue
                break
            out.append(table_xml(rows))
            continue
        if s.startswith("注："):
            out.append(para(s, indent=False, size_half=18, line_400=False))
            i += 1
            continue
        if s.startswith("**图") and s.endswith("**"):
            out.append(para(s[2:-2], align="center", indent=False, size_half=21, line_400=False))
            i += 1
            continue
        if s.startswith("> "):
            s = s[2:]
        if s.startswith("- "):
            s = "• " + s[2:]
            out.append(para(s, align="left", hang=True))
        else:
            out.append(para(s, hang=in_refs))
        i += 1
    return "".join(out)


def build():
    src = SRC.read_text(encoding="utf-8-sig")
    # 统一图/表编号与数字之间的空格（图3-1、表3-1），避免正文与图题格式不一致
    src = re.sub(r"图\s+(\d+-\d+)", r"图\1", src)
    src = re.sub(r"表\s+([A-D]?\d+-\d+)", r"表\1", src)
    cut = src.index("# 第1章")
    front, body_txt = src[:cut], src[cut:]

    meta, abstract_cn, abstract_en, cur = {}, [], [], None
    for ln in front.splitlines():
        s = ln.strip()
        if "=" in s and s.split("=", 1)[0] in (
                "TITLE_CN", "TITLE_EN", "AUTHOR", "STUDENT_ID", "ADVISOR", "UNIT",
                "DISCIPLINE1", "DISCIPLINE2", "FINISH_TIME", "DEFENSE_TIME"):
            k, v = s.split("=", 1)
            meta[k] = v
            continue
        if s == "# 摘要":
            cur = "cn"
            continue
        if s == "# Abstract":
            cur = "en"
            continue
        if cur:
            (abstract_cn if cur == "cn" else abstract_en).append(ln)

    xml = []
    xml.append(para("硕 士 学 位 论 文", align="center", size_half=44, font_east="黑体", line_400=False))
    xml.append(para(" ", align="center", line_400=False))
    t_cn = meta.get("TITLE_CN", "")
    if "：" in t_cn:
        a, b = t_cn.split("：", 1)
        xml.append(para(a + "：", align="center", size_half=30, font_east="黑体", line_400=False))
        xml.append(para(b, align="center", size_half=30, font_east="黑体", line_400=False))
    else:
        xml.append(para(t_cn, align="center", size_half=30, font_east="黑体", line_400=False))
    xml.append(para(" ", align="center", line_400=False))
    for label, key in [("研究生", "AUTHOR"), ("指导教师", "ADVISOR"), ("培养单位", "UNIT"),
                       ("一级学科", "DISCIPLINE1"), ("二级学科", "DISCIPLINE2"),
                       ("完成时间", "FINISH_TIME"), ("答辩时间", "DEFENSE_TIME")]:
        xml.append(para("%s：　%s" % (label, meta.get(key, "")), align="center", size_half=28, line_400=False))
    xml.append(para(" ", align="center", line_400=False))
    xml.append(para("学　　号：　%s" % meta.get("STUDENT_ID", ""), align="center", size_half=24, line_400=False))
    xml.append(pagebreak())

    xml.append(heading("学位论文独创性声明", 1))
    xml.append(para("本人郑重声明：所提交的学位论文是本人在导师指导下进行的研究工作和取得的研究成果。本论文中除引文外，"
                    "所有实验、数据和有关材料均是真实的。本论文中除引文和致谢的内容外，不包含其他人或其它机构已经发表或撰写过的"
                    "研究成果。其他同志对本研究所做的贡献均已在论文中作了声明并表示了谢意。", indent=False, line_400=False))
    xml.append(para("学位论文作者签名：　　　　　　　　　日　　期：　　年　　月　　日", indent=False, line_400=False))
    xml.append(pagebreak())
    xml.append(heading("学位论文使用授权声明", 1))
    xml.append(para("研究生在校攻读学位期间论文工作的知识产权单位属南京师范大学。学校有权保存本学位论文的电子和纸质文档，"
                    "可以借阅或上网公布本学位论文的部分或全部内容，可以采用影印、印等复制手段保存、汇编本学位论文。"
                    "学校可以向国家有关机关或机构送交论文的电子和纸质文档，允许论文被查阅和借阅。", indent=False, line_400=False))
    xml.append(para("学位论文作者签名：　　　　　　　　　指导教师签名：", indent=False, line_400=False))
    xml.append(para("日　　期：　　年　　月　　日　　　　日　　期：　　年　　月　　日", indent=False, line_400=False))
    xml.append(pagebreak())

    xml.append(heading("摘要", 1))
    xml.append("".join(para(s) for s in abstract_cn if s.strip()))
    xml.append(pagebreak())
    xml.append(heading("Abstract", 1))
    xml.append("".join(para(s) for s in abstract_en if s.strip()))
    xml.append(pagebreak())
    xml.append(heading("目录", 1))
    xml.append(toc_field())
    xml.append(pagebreak())

    xml.append(md_to_xml(body_txt.splitlines(keepends=True)))
    new_doc = "".join(xml)

    with zipfile.ZipFile(TEMPLATE) as zin:
        doc = zin.read("word/document.xml").decode("utf-8")
        body_i = doc.find("<w:body>")
        head = doc[: body_i + len("<w:body>")]
        tail_i = doc.rfind("</w:body>")
        sect_i = doc.rfind("<w:sectPr", body_i, tail_i)
        sect_j = doc.find("</w:sectPr>", sect_i)
        sectpr = doc[sect_i: sect_j + len("</w:sectPr>")]
        tail = doc[tail_i + len("</w:body>"):]
        new_doc = head + new_doc + sectpr + "</w:body>" + tail

        ET.fromstring(new_doc.encode("utf-8"))

        rels_name = "word/_rels/document.xml.rels"
        rels = zin.read(rels_name).decode("utf-8")
        add = "".join(
            '<Relationship Id="rIdThesisV5_%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"'
            ' Target="media/thesis_v5_fig_%d.png"/>' % (i, i) for i in range(1, NEXT_RID[0]))
        rels = rels.replace("</Relationships>", add + "</Relationships>")

        # ---- 页眉/页脚：清除模板遗留的旧章节标题，改为统一页眉 + 居中页码 ----
        hdr_rid = re.search(r'<w:headerReference[^>]*r:id="([^"]+)"', sectpr)
        hdr_part = None
        if hdr_rid:
            m = re.search(r'<Relationship[^>]*Id="%s"[^>]*Target="([^"]+)"' % re.escape(hdr_rid.group(1)), rels)
            if m:
                hdr_part = "word/" + m.group(1).lstrip("/").replace("word/", "")
        ftr_rid = "rIdFooterV5"
        ftr_part = "word/footer_v5.xml"
        ftr_rel = ('<Relationship Id="%s" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                   'relationships/footer" Target="footer_v5.xml"/>' % ftr_rid)
        rels = rels.replace("</Relationships>", ftr_rel + "</Relationships>")
        if "<w:footerReference" not in sectpr:
            sectpr = sectpr.replace(
                "</w:sectPr>", '<w:footerReference r:id="%s" w:type="default"/></w:sectPr>' % ftr_rid)
        ctype_part = "[Content_Types].xml"
        ctypes = zin.read(ctype_part).decode("utf-8")
        if "/word/footer_v5.xml" not in ctypes:
            ctypes = ctypes.replace(
                "</Types>",
                '<Override PartName="/word/footer_v5.xml" ContentType="application/vnd.openxmlformats-'
                'officedocument.wordprocessingml.footer+xml"/></Types>')

        run_pr = ('<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="宋体"/>'
                  '<w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>')
        HEADER_XML = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:hdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<w:p><w:pPr><w:jc w:val="center"/>'
            '<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="auto"/></w:pBdr>'
            '</w:pPr><w:r>' + run_pr + '<w:t>南京师范大学硕士学位论文</w:t></w:r></w:p></w:hdr>')
        FOOTER_XML = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>'
            '<w:r>' + run_pr + '<w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r>' + run_pr + '<w:instrText xml:space="preserve"> PAGE </w:instrText></w:r>'
            '<w:r>' + run_pr + '<w:fldChar w:fldCharType="separate"/></w:r>'
            '<w:r>' + run_pr + '<w:t>1</w:t></w:r>'
            '<w:r>' + run_pr + '<w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')

        new_doc = head + "".join(xml) + sectpr + "</w:body>" + tail
        ET.fromstring(new_doc.encode("utf-8"))

        out_path = OUT
        if out_path.exists():
            try:
                out_path.unlink()
            except PermissionError:
                out_path = out_path.with_name(out_path.stem + "_新" + out_path.suffix)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "word/document.xml":
                    data = new_doc.encode("utf-8")
                elif item.filename == rels_name:
                    data = rels.encode("utf-8")
                elif item.filename == ctype_part:
                    data = ctypes.encode("utf-8")
                elif hdr_part and item.filename == hdr_part:
                    data = HEADER_XML.encode("utf-8")
                zout.writestr(item, data)
            for name, blob in MEDIA:
                zout.writestr(name, blob)
            zout.writestr(ftr_part, FOOTER_XML.encode("utf-8"))

    print("插图报告：")
    for r in REPORT:
        print("  ", r)
    print(f"OK -> {out_path}  ({out_path.stat().st_size/1024:.0f} KB, 内嵌图 {len(MEDIA)} 张)")


if __name__ == "__main__":
    build()
