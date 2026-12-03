# -*- coding: utf-8 -*-
"""生成课件 PPTX：29 页，每页含讲师备注。

用法：
    python generator/build_deck.py
输出：
    release/knowledge-admin-training-3181.pptx
"""
import json
import pathlib
import sys

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import deck_content as C  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
release = ROOT / "release"
WF = ROOT / "docs" / "wireframes"
FONT = "微软雅黑"

NAVY = RGBColor(0x16, 0x32, 0x4F)
ACCENT = RGBColor(0xC4, 0x6A, 0x1B)
TEAL = RGBColor(0x1F, 0x7A, 0x6B)
RED = RGBColor(0xB2, 0x3A, 0x3A)
GRAY = RGBColor(0x6B, 0x7A, 0x90)
LIGHT = RGBColor(0xF5, 0xF7, 0xFA)
LINE = RGBColor(0xD9, 0xE0, 0xEA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1B, 0x2A, 0x41)
PALE_T = RGBColor(0xF1, 0xF7, 0xF5)
PALE_R = RGBColor(0xF8, 0xF1, 0xF1)

SW, SH = 13.333, 7.5


def style_run(run, size=14, bold=False, color=INK, font=FONT, italic=False):
    f = run.font
    f.name = font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    rpr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set("typeface", font)


def textbox(slide, x, y, w, h, name=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    if name:
        box.name = name
    return box


def para(tf, text, size=16, bold=False, color=INK, space_after=8, first=False,
         align=PP_ALIGN.LEFT, line_spacing=1.22, font=FONT):
    tf = tf.text_frame if hasattr(tf, "text_frame") else tf
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    style_run(r, size=size, bold=bold, color=color, font=font)
    return p


def rect(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, line_w=1.0):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w)
    sh.shadow.inherit = False
    if sh.has_text_frame:
        sh.text_frame.word_wrap = True
    return sh


def chrome(slide, idx, total, dark=False):
    """页眉装饰线与页脚。"""
    bar = RGBColor(0x2A, 0x44, 0x63) if dark else LINE
    rect(slide, 0.75, 0.34, 11.83, 0.035, fill=bar)
    rect(slide, 0.75, 0.34, 1.55, 0.035, fill=ACCENT)
    foot_color = RGBColor(0x9A, 0xAB, 0xC0) if dark else GRAY
    ft = textbox(slide, 0.75, 6.94, 8.0, 0.3)
    para(ft, "知识管理员培训 · 示例会员空间平台（虚构）", size=8.5, color=foot_color, first=True,
         space_after=0)
    pn = textbox(slide, 10.8, 6.94, 1.78, 0.3)
    para(pn, "%02d / %d" % (idx, total), size=9, color=foot_color, first=True,
         align=PP_ALIGN.RIGHT, space_after=0)


def title_block(slide, text, size=25):
    tb = textbox(slide, 0.75, 0.62, 11.83, 0.95, name="SlideTitle")
    para(tb, text, size=size, bold=True, color=NAVY, first=True, space_after=0,
         line_spacing=1.08)
    return tb


def bullet_block(slide, items, x, y, w, h, size=16, gap=11, color=INK, bullet="• "):
    tb = textbox(slide, x, y, w, h, name="SlideBody")
    for i, it in enumerate(items):
        para(tb, bullet + it, size=size, color=color, first=(i == 0), space_after=gap,
             line_spacing=1.28)
    return tb


# ---------------------------------------------------------------- 各类版式
def build_cover(prs, s, idx, total):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rect(slide, 0, 0, SW, SH, fill=NAVY)
    rect(slide, 0, 0, 0.16, SH, fill=ACCENT)
    rect(slide, 1.0, 1.62, 2.3, 0.06, fill=ACCENT)
    tb = textbox(slide, 1.0, 1.95, 10.6, 1.4, name="SlideTitle")
    para(tb, s["title"], size=48, bold=True, color=WHITE, first=True, space_after=0)
    sub = textbox(slide, 1.0, 3.45, 10.2, 1.2)
    para(sub, s["subtitle"], size=19, color=RGBColor(0xC7, 0xD6, 0xE6), first=True, space_after=0)
    meta = textbox(slide, 1.0, 5.55, 10.2, 0.9)
    para(meta, s["meta"], size=12.5, color=RGBColor(0x9A, 0xB3, 0xCC), first=True, space_after=4)
    para(meta, "全部界面与数据为虚构示例，不涉及真实企业与个人信息", size=11.5,
         color=RGBColor(0x8C, 0xA2, 0xBC), space_after=0)
    return slide


def build_toc(prs, s, idx, total, pages):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(slide, idx, total)
    title_block(slide, s["title"])
    rows = [(n, C.CHAPTER_SHORT[n], pages[n]) for n in sorted(pages)]
    cols = [rows[:4], rows[4:]]
    xs = [0.95, 6.95]
    for ci, group in enumerate(cols):
        tb = textbox(slide, xs[ci], 1.95, 5.55, 4.3, name="TocColumn%d" % (ci + 1))
        for i, (n, name, pg) in enumerate(group):
            width = sum(1.0 if ord(ch) > 0x2E80 else 0.56 for ch in name)
            dots = max(4, int(21 - width))
            line = "第 %d 章  %s %s %d" % (n, name, "·" * dots, pg)
            para(tb, line, size=14, color=INK, first=(i == 0), space_after=22,
                 line_spacing=1.2)
    note = textbox(slide, 0.95, 6.25, 11.4, 0.5)
    para(note, "说明：页码为本课件的实际页序，与右上角页脚编号一致。", size=10.5,
         color=GRAY, first=True, space_after=0)
    return slide


def build_bullets(prs, s, idx, total):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(slide, idx, total)
    title_block(slide, s["title"], size=(23 if len(s["title"]) > 26 else 26))
    bullet_block(slide, s["bullets"], 0.95, 1.95, 11.3, 4.6, size=16, gap=13)
    return slide


def build_table(prs, s, idx, total):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(slide, idx, total)
    title_block(slide, s["title"], size=23)
    spec = s["table"]
    n_rows = len(spec["rows"]) + 1
    n_cols = len(spec["headers"])
    widths = spec.get("widths") or [11.4 / n_cols] * n_cols
    total_w = sum(widths)
    top = 1.85
    row_h = 0.62
    height = 0.5 + row_h * len(spec["rows"])
    shape = slide.shapes.add_table(n_rows, n_cols, Inches(0.95), Inches(top),
                                   Inches(11.4), Inches(height))
    shape.name = "SlideTable"
    table = shape.table
    table.first_row = True
    table.horz_banding = False
    for i, w in enumerate(widths):
        table.columns[i].width = Emu(int(Inches(11.4) * w / total_w))
    table.rows[0].height = Inches(0.5)
    for r in range(1, n_rows):
        table.rows[r].height = Inches(row_h)
    for ci, h in enumerate(spec["headers"]):
        cell = table.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.margin_left = Inches(0.12)
        cell.margin_right = Inches(0.08)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = h
        style_run(r, size=13, bold=True, color=WHITE)
    for ri, row in enumerate(spec["rows"], start=1):
        for ci, val in enumerate(row):
            cell = table.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if ri % 2 else LIGHT
            cell.margin_left = Inches(0.12)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            r = p.add_run()
            r.text = val
            style_run(r, size=12, bold=(ci == 0), color=(NAVY if ci == 0 else INK))
    if s.get("bullets_below"):
        bullet_block(slide, s["bullets_below"], 0.95, top + height + 0.35, 11.3, 1.4,
                     size=14, gap=8)
    return slide


def build_compare(prs, s, idx, total):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(slide, idx, total)
    title_block(slide, s["title"], size=24)
    rule = textbox(slide, 0.95, 1.62, 11.4, 0.42)
    para(rule, s["rule"], size=12.5, color=GRAY, first=True, space_after=0)
    cards = [(0.95, s["left_title"], s["left"], TEAL, PALE_T),
             (6.95, s["right_title"], s["right"], RED, PALE_R)]
    for x, head, items, color, pale in cards:
        rect(slide, x, 2.12, 5.42, 3.02, fill=pale, line=LINE, line_w=1.0)
        rect(slide, x, 2.12, 5.42, 0.5, fill=color)
        hb = textbox(slide, x + 0.22, 2.21, 5.0, 0.34)
        para(hb, head, size=13, bold=True, color=WHITE, first=True, space_after=0)
        body = textbox(slide, x + 0.22, 2.78, 4.98, 2.6)
        for i, it in enumerate(items):
            para(body, it, size=13, color=INK, first=(i == 0), space_after=10,
                 line_spacing=1.22)
    if s.get("takeaway"):
        rect(slide, 0.95, 5.46, 11.42, 0.78, fill=LIGHT, line=LINE, line_w=1.0)
        rect(slide, 0.95, 5.46, 0.08, 0.78, fill=ACCENT)
        tb = textbox(slide, 1.22, 5.62, 10.9, 0.5)
        para(tb, s["takeaway"], size=13.5, bold=True, color=NAVY, first=True, space_after=0)
    return slide


def build_image(prs, s, idx, total):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    chrome(slide, idx, total)
    title_block(slide, s["title"], size=22)
    pic_w = 8.15
    pic_h = pic_w * 9.0 / 16.0
    pic = slide.shapes.add_picture(str(WF / s["image"]), Inches(0.75), Inches(1.72),
                                   width=Inches(pic_w))
    pic.name = "Wireframe"
    rect(slide, 0.75, 1.72, pic_w, pic_h, line=LINE, line_w=1.0)
    bx = 9.28
    rect(slide, bx - 0.16, 1.72, 0.04, pic_h, fill=ACCENT)
    tb = textbox(slide, bx, 1.76, 3.28, pic_h - 0.05, name="SlideBody")
    for i, it in enumerate(s["bullets"]):
        para(tb, "· " + it, size=10.8, color=INK, first=(i == 0), space_after=8,
             line_spacing=1.22)
    return slide


def build_closing(prs, s, idx, total):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    rect(slide, 0, 0, SW, SH, fill=NAVY)
    rect(slide, 0, 0, 0.16, SH, fill=ACCENT)
    tb = textbox(slide, 0.95, 0.85, 11.4, 0.95, name="SlideTitle")
    para(tb, s["title"], size=30, bold=True, color=WHITE, first=True, space_after=0)
    rect(slide, 0.95, 1.85, 2.0, 0.05, fill=ACCENT)
    body = textbox(slide, 0.95, 2.15, 11.2, 3.9, name="SlideBody")
    for i, it in enumerate(s["bullets"]):
        para(body, "· " + it, size=15.5, color=RGBColor(0xDD, 0xE7, 0xF2),
             first=(i == 0), space_after=13, line_spacing=1.3)
    ft = textbox(slide, 0.95, 6.55, 9.0, 0.4)
    para(ft, "课程结束 · 谢谢", size=12, color=RGBColor(0x9A, 0xB3, 0xCC), first=True,
         space_after=0)
    return slide


def generator():
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    total = len(C.SLIDES)

    pages = {}
    for i, s in enumerate(C.SLIDES):
        ch = s.get("chapter")
        if ch and ch not in pages:
            pages[ch] = i + 1

    builders = {
        "cover": build_cover,
        "toc": lambda p, s, i, t: build_toc(p, s, i, t, pages),
        "bullets": build_bullets,
        "table": build_table,
        "compare": build_compare,
        "image": build_image,
        "closing": build_closing,
    }
    for i, s in enumerate(C.SLIDES):
        fn = builders[s["kind"]]
        slide = fn(prs, s, i + 1, total)
        slide.notes_slide.notes_text_frame.text = s["note"]

    release.mkdir(parents=True, exist_ok=True)
    out = release / "knowledge-admin-training-3181.pptx"
    prs.save(str(out))
    manifest = {
        "slides": total,
        "chapter_pages": pages,
        "items": [{"page": i + 1, "kind": s["kind"], "chapter": s.get("chapter"),
                   "title": s["title"], "image": s.get("image"),
                   "notes_chars": len(s["note"])}
                  for i, s in enumerate(C.SLIDES)],
    }
    (release / "deck-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("slides:", total)
    print("chapter pages:", pages)
    print("saved:", out.name, out.stat().st_size, "bytes")
    for i, s in enumerate(C.SLIDES):
        print("  %02d  ch=%-4s %-8s %s" % (i + 1, s.get("chapter"), s["kind"], s["title"]))


if __name__ == "__main__":
    generator()
