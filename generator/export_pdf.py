# -*- coding: utf-8 -*-
"""用本机 PowerPoint 把 PPTX 导出为 PDF（Windows + Office 环境）。

用法：
    python generator/export_pdf.py
说明：
    仅使用本机已安装的 PowerPoint 做格式转换，不联网、不上传任何内容。
    没有 Office 的环境可跳过本步骤，PPTX 本身即为源文件。
"""
import pathlib
import sys

release = pathlib.Path(__file__).resolve().parent.parent / "release"
PPTX = release / "knowledge-admin-training-3181.pptx"
PDF = release / "knowledge-admin-training-3181.pdf"


def main():
    if not PPTX.exists():
        print("缺少源文件：", PPTX.name)
        return 2
    try:
        import pythoncom
        import win32com.client
    except ImportError:
        print("未安装 pywin32，跳过 PDF 导出（PPTX 已生成）")
        return 3
    pythoncom.CoInitialize()
    app = win32com.client.Dispatch("PowerPoint.Application")
    pres = None
    try:
        pres = app.Presentations.Open(str(PPTX), WithWindow=False)
        # 32 = ppSaveAsPDF
        pres.SaveAs(str(PDF), 32)
        pages = pres.Slides.Count
    finally:
        if pres is not None:
            pres.Close()
        app.Quit()
        pythoncom.CoUninitialize()
    print("pdf pages:", pages)
    print("saved:", PDF.name, PDF.stat().st_size, "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
