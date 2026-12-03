# -*- coding: utf-8 -*-
"""从 PPTX 导出讲师备注为 Markdown（逐页对应）。

用法：
    python generator/export_notes.py
输出：
    speaker-notes/speaker-notes.md
"""
import pathlib
import re

from pptx import Presentation

ROOT = pathlib.Path(__file__).resolve().parent.parent
PPTX = ROOT / "release" / "knowledge-admin-training-3181.pptx"
OUT = ROOT / "speaker-notes" / "speaker-notes.md"


def slide_title(slide, idx):
    for shape in slide.shapes:
        if shape.name == "SlideTitle" and shape.has_text_frame:
            return shape.text_frame.text.strip()
    return "第 %02d 页" % idx


def main():
    prs = Presentation(str(PPTX))
    lines = [
        "# 讲师备注（共 %d 页）" % len(prs.slides.__iter__.__self__._sldIdLst),
        "",
        "本文件由 release 目录下的 PPTX 自动导出，与课件逐页对应，可直接打印给讲师使用。",
        "每页备注含建议时长、讲解要点与现场提问，全部案例均为虚构示例。",
        "",
        "| 页 | 标题 | 备注字数 |",
        "| --- | --- | --- |",
    ]
    rows = []
    for i, slide in enumerate(prs.slides, start=1):
        title = slide_title(slide, i)
        note = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ""
        rows.append((i, title, note))
        lines.append("| %02d | %s | %d |" % (i, title, len(note)))
    lines.append("")
    for i, title, note in rows:
        lines.append("## 第 %02d 页 · %s" % (i, title))
        lines.append("")
        lines.append(note)
        lines.append("")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("pages:", len(rows))
    print("notes total chars:", sum(len(n) for _, _, n in rows))
    print("saved:", OUT.name, OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
