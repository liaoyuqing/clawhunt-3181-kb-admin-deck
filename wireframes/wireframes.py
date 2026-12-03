# -*- coding: utf-8 -*-
"""线框示意图生成脚本（matplotlib，纯矢量绘制，无外部图片素材）。

用法：
    python wireframes/wireframes.py --out docs/wireframes

生成 9 张 16:9 线框示意图，供课件正文引用。所有企业名、人名、编号均为虚构示例。
"""
import argparse
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, FancyArrowPatch, Circle, Polygon

INK = "#1B2A41"
MUTED = "#6B7A90"
LINE = "#C9D3E0"
NAVY = "#16324F"
ACCENT = "#C46A1B"
TEAL = "#1F7A6B"
RED = "#B23A3A"
AMBER = "#B7791F"
BG = "#FFFFFF"
SOFT = "#F5F7FA"
SOFT2 = "#EDF2F8"
GRAY_CHIP = "#8C97A8"

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

W, H = 16.0, 9.0


def canvas():
    fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), W, H, facecolor=SOFT2, edgecolor="none", zorder=0))
    return fig, ax


def rbox(ax, x, y, w, h, fc=BG, ec=LINE, lw=1.0, r=0.10, z=2, alpha=1.0, ls="-"):
    if r <= 0:
        p = Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw,
                      zorder=z, alpha=alpha, linestyle=ls)
    else:
        p = FancyBboxPatch((x, y), w, h,
                           boxstyle="round,pad=0,rounding_size=%s" % r,
                           facecolor=fc, edgecolor=ec, linewidth=lw,
                           zorder=z, alpha=alpha, linestyle=ls)
    ax.add_patch(p)
    return p


def box_top(ax, x, top, w, h, **kw):
    return rbox(ax, x, H - top - h, w, h, **kw)


def t(ax, x, y, s, size=10, color=INK, ha="left", va="center", weight="normal", z=6):
    ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va,
            fontweight=weight, zorder=z, linespacing=1.45)


def tt(ax, x, top, s, **kw):
    kw.setdefault("va", "top")
    ax.text(x, H - top, s, fontsize=kw.pop("size", 10), color=kw.pop("color", INK),
            ha=kw.pop("ha", "left"), va="top", fontweight=kw.pop("weight", "normal"),
            zorder=kw.pop("z", 6), linespacing=kw.pop("linespacing", 1.45))


def chip(ax, x, y, w, h, label, fc, tc="#FFFFFF", size=8.2, ec="none", bold=True):
    rbox(ax, x, y, w, h, fc=fc, ec=ec, lw=0.8, r=h / 2.0)
    t(ax, x + w / 2.0, y + h / 2.0, label, size=size, color=tc, ha="center",
      weight=("bold" if bold else "normal"))


def chip_top(ax, x, top, w, h, label, fc, **kw):
    chip(ax, x, H - top - h, w, h, label, fc, **kw)


def window(ax, title, subtitle="", tag=""):
    box_top(ax, 0.28, 0.22, 15.44, 8.56, fc=BG, ec="#B9C6D8", lw=1.6, r=0.16)
    box_top(ax, 0.30, 0.24, 15.40, 0.66, fc=NAVY, ec=NAVY, lw=0, r=0.10)
    for i, c in enumerate(["#E06C6C", "#E0B96C", "#6FBF8F"]):
        ax.add_patch(Circle((0.68 + i * 0.28, H - 0.57), 0.062, facecolor=c,
                            edgecolor="none", zorder=8))
    t(ax, 1.62, H - 0.57, title, size=12, color="#FFFFFF", weight="bold")
    if subtitle:
        t(ax, 15.55, H - 0.57, subtitle, size=9, color="#C7D6E6", ha="right")
    if tag:
        t(ax, 0.30, H - 1.02, tag, size=8.6, color=MUTED)


def panel(ax, x, top, w, h, title="", fc=SOFT):
    box_top(ax, x, top, w, h, fc=fc, ec=LINE, lw=1.0, r=0.10)
    if title:
        t(ax, x + 0.16, H - top - 0.26, title, size=9.6, color=MUTED, weight="bold")
        ax.plot([x + 0.16, x + w - 0.16], [H - top - 0.44, H - top - 0.44],
                color=LINE, lw=0.9, zorder=3)


def table(ax, x, top, w, headers, rows, widths, row_h=0.46, head_h=0.42,
          size=8.6, head_fc=NAVY, zebra=SOFT, aligns=None, chips=None):
    """返回每个数据单元格的 (x, top, w, h)，便于叠加状态徽章。"""
    total = float(sum(widths))
    xs, cx = [], x
    for wd in widths:
        xs.append(cx)
        cx += wd / total * w
    box_top(ax, x, top, w, head_h, fc=head_fc, ec=head_fc, lw=0, r=0)
    for i, hd in enumerate(headers):
        t(ax, xs[i] + 0.10, H - top - head_h / 2.0, hd, size=size - 0.2,
          color="#FFFFFF", weight="bold")
    cells = {}
    cy = top + head_h
    for ri, row in enumerate(rows):
        fc = zebra if ri % 2 else BG
        box_top(ax, x, cy, w, row_h, fc=fc, ec=LINE, lw=0.6, r=0)
        for ci, cell in enumerate(row):
            cw = widths[ci] / total * w
            cells[(ri, ci)] = (xs[ci], cy, cw, row_h)
            al = (aligns or ["left"] * len(headers))[ci]
            if chips and (ri, ci) in chips:
                lbl, color = chips[(ri, ci)]
                chipw = min(cw - 0.20, 1.02)
                chip(ax, xs[ci] + (cw - chipw) / 2.0, H - cy - row_h + 0.11, chipw,
                     row_h - 0.22, lbl, color, size=7.6)
            else:
                tx = xs[ci] + (0.10 if al == "left" else cw / 2.0)
                t(ax, tx, H - cy - row_h / 2.0, cell, size=size,
                  color=(INK if ci == 0 else MUTED),
                  ha=(al if al == "center" else "left"))
        cy += row_h
    box_top(ax, x, top, w, head_h + row_h * len(rows), fc="none", ec=LINE, lw=1.0, r=0)
    return cells


def arrow(ax, x1, y1, x2, y2, color=MUTED, lw=1.2, ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                                 arrowstyle="-|>", mutation_scale=12,
                                 color=color, lw=lw, linestyle=ls, zorder=5,
                                 connectionstyle="arc3,rad=%s" % rad,
                                 shrinkA=2, shrinkB=2))


def label_row(ax, x, top, key, val, kw=2.6, size=9.0):
    t(ax, x, H - top, key, size=size, color=MUTED)
    t(ax, x + kw, H - top, val, size=size, color=INK)


# ---------------------------------------------------------------- 01 知识库列表
def wf_knowledge_list():
    fig, ax = canvas()
    window(ax, "示例会员空间平台 · 知识库", "知识管理员视图（演示数据）")
    panel(ax, 0.52, 1.06, 4.05, 7.34, "空间与目录树")
    sp = [("招商中心", NAVY), ("会员服务", SOFT2), ("场地运营", SOFT2), ("职能共享", SOFT2)]
    for i, (name, fc) in enumerate(sp):
        box_top(ax, 0.70, 1.62 + i * 0.52, 3.70, 0.44, fc=fc, ec=LINE, lw=0.8, r=0.06)
        t(ax, 0.84, H - (1.62 + i * 0.52) - 0.22, "· " + name, size=8.8,
          color=("#FFFFFF" if fc == NAVY else INK),
          weight=("bold" if fc == NAVY else "normal"))
    tree = [("带看与接待", 0.30, False), ("带看预约与改期规则", 0.62, True),
            ("带看迟到与爽约处理", 0.62, False), ("报价与折扣", 0.30, False),
            ("会员报价区间（A 类）", 0.62, False), ("会员续费与升级", 0.30, False)]
    for i, (name, ind, active) in enumerate(tree):
        yy = 3.92 + i * 0.46
        if active:
            box_top(ax, 0.70, yy - 0.20, 3.70, 0.40, fc="#E7EEF6", ec="none", lw=0, r=0.06)
        t(ax, 0.80 + ind, H - yy, name, size=8.2,
          color=(NAVY if active else MUTED), weight=("bold" if active else "normal"))
    t(ax, 0.70, H - 6.92, "共 4 个空间 · 18 个目录", size=8.0, color=MUTED)

    panel(ax, 4.80, 1.06, 10.60, 7.34, "")
    box_top(ax, 4.96, 1.42, 4.60, 0.42, fc=BG, ec=LINE, lw=0.9, r=0.06)
    t(ax, 5.12, H - 1.63, "搜索标题、正文、出处", size=8.4, color="#9AA7B8")
    for i, (lb, act) in enumerate([("全部状态", True), ("已发布", False), ("待复审", False), ("草稿", False)]):
        chipw = 1.16 if i == 0 else 0.98
        chip_top(ax, 9.72 + i * 1.08, 1.42, chipw, 0.42, lb,
                 (NAVY if act else "#DCE4EF"), tc=("#FFFFFF" if act else INK), size=7.8)
    box_top(ax, 13.94, 1.42, 1.30, 0.42, fc=ACCENT, ec=ACCENT, lw=0, r=0.06)
    t(ax, 14.59, H - 1.63, "+ 新建条目", size=8.2, color="#FFFFFF", ha="center", weight="bold")

    rows = [["会员入驻后 7 日内首次回访", "已发布", "指定岗位", "会员服务专员", "2027-03-31", "林小满"],
            ["招商带看预约与改期规则", "已发布", "全员", "—", "2027-06-30", "周远"],
            ["会议室预订与取消时限", "待复审", "全员", "—", "2026-12-31", "许禾"],
            ["会员续费话术（B 类会员）", "待审", "指定岗位", "会员服务专员", "2027-01-31", "林小满"],
            ["场地活动布展安全须知", "草稿", "指定岗位", "场地运营", "—", "许禾"],
            ["2025 年度会员权益说明", "已归档", "全员", "—", "2025-12-31", "周远"]]
    colors = {"已发布": TEAL, "待审": AMBER, "待复审": ACCENT, "草稿": GRAY_CHIP, "已归档": "#A9B3C2"}
    table(ax, 4.96, 2.02, 10.28,
          ["标题", "状态", "可见范围", "适用岗位", "有效期", "负责人"],
          rows, [4.30, 1.32, 1.42, 1.72, 1.42, 1.10], row_h=0.52,
          chips={(i, 1): (rows[i][1], colors[rows[i][1]]) for i in range(len(rows))})
    t(ax, 4.96, H - 5.94, "共 128 条 · 已发布 96 · 待复审 12 · 待审 5 · 草稿 11 · 已归档 4",
      size=8.0, color=MUTED)
    box_top(ax, 4.96, 6.24, 10.28, 1.26, fc="#FBF7EF", ec="#E6D6B8", lw=1.0, r=0.08)
    tt(ax, 5.14, 6.38, "状态徽章说明（与第 5 章一致）", size=9.0, color=AMBER, weight="bold")
    tt(ax, 5.14, 6.76,
       "草稿：新建默认，仅作者与知识管理员可见　待审：已提交，等待审核人处理　已发布：进入检索与 AI 引用\n"
       "待复审：有效期到期前 14 天自动转入　已归档：退出检索，保留历史与出处",
       size=8.4, color=INK)
    fig.savefig(OUT / "wf-01-knowledge-list.png", facecolor=SOFT2)
    plt.close(fig)


# ---------------------------------------------------------------- 02 AI 回答带出处
def wf_ai_answer():
    fig, ax = canvas()
    window(ax, "员工 AI 助手（示例）", "回答必须带出处")
    panel(ax, 0.52, 1.06, 8.90, 7.34, "对话")
    box_top(ax, 5.10, 1.66, 4.02, 0.66, fc=NAVY, ec=NAVY, lw=0, r=0.10)
    tt(ax, 5.26, 1.80, "新会员入驻后多久内要完成首次回访？", size=9.0, color="#FFFFFF")
    box_top(ax, 0.72, 2.52, 7.40, 1.42, fc=BG, ec=LINE, lw=1.0, r=0.10)
    tt(ax, 0.92, 2.68,
       "根据知识库条目《会员入驻后 7 日内首次回访》（SOP-MEM-003 v3）：入驻后 7 个自然日内\n"
       "完成首次回访，遇法定节假日顺延，回访方式为电话或企业微信。",
       size=9.2, color=INK)
    box_top(ax, 0.72, 4.10, 7.40, 1.72, fc="#F2F7F5", ec="#BBD8CE", lw=1.1, r=0.10)
    t(ax, 0.92, H - 4.32, "出处", size=8.4, color=TEAL, weight="bold")
    tt(ax, 0.92, 4.46,
       "SOP-MEM-003 · 会员入驻回访流程（v3）\n"
       "负责人 林小满 · 有效期至 2027-03-31 · 可见范围 指定岗位（会员服务专员）",
       size=8.4, color=INK)
    box_top(ax, 5.94, 5.36, 1.98, 0.34, fc=TEAL, ec=TEAL, lw=0, r=0.06)
    t(ax, 6.93, H - 5.53, "查看原文", size=7.8, color="#FFFFFF", ha="center", weight="bold")
    t(ax, 0.92, H - 5.53, "来源条目状态：已发布", size=8.2, color=MUTED)

    box_top(ax, 0.72, 6.10, 7.40, 0.72, fc=BG, ec=LINE, lw=1.0, r=0.08)
    t(ax, 0.92, H - 6.46, "继续提问……", size=8.6, color="#9AA7B8")
    box_top(ax, 7.12, 6.22, 0.86, 0.48, fc=SOFT2, ec=LINE, lw=0.8, r=0.06)
    t(ax, 7.55, H - 6.46, "发送", size=8.0, color=MUTED, ha="center")

    panel(ax, 9.58, 1.06, 5.82, 7.34, "本次引用的条目")
    label_row(ax, 9.76, 1.76, "标题", "会员入驻后 7 日内首次回访")
    label_row(ax, 9.76, 2.14, "编号", "SOP-MEM-003")
    label_row(ax, 9.76, 2.52, "版本", "v3（2026-09-12 发布）")
    label_row(ax, 9.76, 2.90, "出处", "回访管理办法 第 2 节")
    label_row(ax, 9.76, 3.28, "适用岗位", "会员服务专员、招商业务员")
    label_row(ax, 9.76, 3.66, "可见范围", "指定岗位")
    label_row(ax, 9.76, 4.04, "有效期至", "2027-03-31")
    label_row(ax, 9.76, 4.42, "负责人", "林小满")
    label_row(ax, 9.76, 4.80, "状态", "已发布")
    box_top(ax, 9.76, 5.14, 5.44, 1.42, fc="#FBF7EF", ec="#E6D6B8", lw=1.0, r=0.08)
    tt(ax, 9.92, 5.28, "检索条件（只读）", size=8.4, color=AMBER, weight="bold")
    tt(ax, 9.92, 5.62,
       "状态 = 已发布；有效期 >= 当天；\n可见范围包含提问人所在岗位。",
       size=8.2, color=INK)
    box_top(ax, 9.76, 6.72, 5.44, 1.30, fc="#F6F1F1", ec="#E3C9C9", lw=1.0, r=0.08)
    tt(ax, 9.92, 6.86, "不满足条件时的提示", size=8.4, color=RED, weight="bold")
    tt(ax, 9.92, 7.18, "暂无已发布条目可引用，请联系知识管理员。", size=8.2, color=INK)
    fig.savefig(OUT / "wf-02-ai-answer.png", facecolor=SOFT2)
    plt.close(fig)


# ---------------------------------------------------------------- 03 目录与命名
def wf_naming():
    fig, ax = canvas()
    window(ax, "目录结构与命名规则", "四层结构，编号由系统生成")
    panel(ax, 0.52, 1.06, 7.55, 7.34, "目录树（示例）")
    nodes = [(0, "招商中心", "SP-ZS", NAVY, True),
             (1, "带看与接待", "ZS-DK", SOFT2, False),
             (2, "带看预约与改期规则", "ZS-DK-001", "#E7EEF6", True),
             (2, "带看迟到与爽约处理", "ZS-DK-002", BG, False),
             (1, "报价与折扣", "ZS-BJ", SOFT2, False),
             (2, "会员报价区间（A 类）", "ZS-BJ-001", BG, False),
             (0, "会员服务", "SP-MEM", SOFT2, False),
             (1, "会员入驻", "MEM-RZ", SOFT2, False),
             (2, "会员入驻后 7 日内首次回访", "MEM-RZ-001", BG, False)]
    for i, (lv, name, code, fc, active) in enumerate(nodes):
        yy = 1.62 + i * 0.60
        box_top(ax, 0.70 + lv * 0.52, yy, 6.60 - lv * 0.52, 0.48, fc=fc,
                ec=(NAVY if active else LINE), lw=(1.2 if active else 0.8), r=0.06)
        t(ax, 0.86 + lv * 0.52, H - yy - 0.24, name, size=8.6,
          color=("#FFFFFF" if fc == NAVY else (NAVY if active else INK)),
          weight=("bold" if active else "normal"))
        t(ax, 6.98, H - yy - 0.24, code, size=8.0, color=MUTED, ha="right")
    t(ax, 0.70, H - 7.30, "层级：空间 → 目录 → 子目录 → 条目，最多四层", size=8.4, color=MUTED)

    panel(ax, 8.22, 1.06, 7.18, 7.34, "命名规则")
    cards = [("目录命名", "<空间>-<业务域>-<子域>", "用平台词表，不用同义词：带看 不等于 接待"),
             ("条目命名", "<动词短语> + <对象> +（<场景>）", "标题即结论，20 字内可读完"),
             ("编号", "SP-DIR-NNN，系统生成", "人工不改、不复用、不跨目录")]
    for i, (k, v, note) in enumerate(cards):
        yy = 1.62 + i * 1.28
        box_top(ax, 8.40, yy, 6.82, 1.12, fc=BG, ec=LINE, lw=1.0, r=0.08)
        t(ax, 8.58, H - yy - 0.24, k, size=9.0, color=NAVY, weight="bold")
        tt(ax, 8.58, yy + 0.36, v, size=9.0, color=ACCENT, weight="bold")
        tt(ax, 8.58, yy + 0.72, note, size=8.0, color=MUTED)
    box_top(ax, 8.40, 5.52, 6.82, 1.06, fc="#F2F7F5", ec="#BBD8CE", lw=1.0, r=0.08)
    tt(ax, 8.58, 5.66, "正例", size=8.6, color=TEAL, weight="bold")
    tt(ax, 9.18, 5.66, "会员入驻后 7 日内首次回访　/　带看预约与改期规则", size=8.2, color=INK)
    box_top(ax, 8.40, 6.70, 6.82, 1.16, fc="#F6F1F1", ec="#E3C9C9", lw=1.0, r=0.08)
    tt(ax, 8.58, 6.84, "反例", size=8.6, color=RED, weight="bold")
    tt(ax, 9.18, 6.84, "新文档 3　/　其他事项　/　临时（勿删）", size=8.2, color=INK)
    tt(ax, 8.58, 7.24, "无法从标题判断内容，检索命中率低，复审时无人认领。", size=8.0, color=MUTED)
    fig.savefig(OUT / "wf-03-naming.png", facecolor=SOFT2)
    plt.close(fig)


# ---------------------------------------------------------------- 04 可见范围编辑
def wf_visibility():
    fig, ax = canvas()
    window(ax, "知识库 · 编辑条目", "可见范围与敏感信息")
    panel(ax, 0.52, 1.06, 9.20, 7.34, "条目字段")
    label_row(ax, 0.72, 1.68, "标题", "会员续费话术（B 类会员）", kw=1.30, size=9.0)
    box_top(ax, 0.72, 2.06, 5.90, 0.40, fc=BG, ec=LINE, lw=0.9, r=0.05)
    t(ax, 0.88, H - 2.26, "会员续费话术（B 类会员）", size=8.6)
    t(ax, 6.80, H - 1.68, "负责人", size=8.4, color=MUTED)
    box_top(ax, 6.80, 2.06, 2.74, 0.40, fc=BG, ec=LINE, lw=0.9, r=0.05)
    t(ax, 6.96, H - 2.26, "林小满", size=8.6)

    box_top(ax, 0.72, 2.62, 8.82, 1.30, fc=BG, ec=LINE, lw=0.9, r=0.05)
    tt(ax, 0.88, 2.76,
       "B 类会员续费窗口为到期前 30 天；话术须说明权益不变、价格按当季口径，\n"
       "不得承诺额外赠期。续费金额以系统订单为准，不在本条写死。",
       size=8.4)
    label_row(ax, 0.72, 4.14, "出处", "会员续费管理办法 第 3 节（v2）", kw=1.30, size=9.0)
    label_row(ax, 0.72, 4.52, "适用岗位", "会员服务专员、招商业务员", kw=1.30, size=9.0)
    label_row(ax, 0.72, 4.90, "有效期至", "2027-01-31（到期前 14 天提醒复审）", kw=1.30, size=9.0)

    t(ax, 0.72, H - 5.34, "可见范围", size=9.0, color=MUTED, weight="bold")
    opts = [("全员", False), ("指定岗位", True), ("指定人", False)]
    for i, (lb, sel) in enumerate(opts):
        x = 0.72 + i * 1.86
        box_top(ax, x, 5.46, 1.66, 0.46, fc=("#E7EEF6" if sel else BG),
                ec=(NAVY if sel else LINE), lw=(1.4 if sel else 0.9), r=0.06)
        ax.add_patch(Circle((x + 0.22, H - 5.69), 0.075,
                            facecolor=(NAVY if sel else BG), edgecolor=(NAVY if sel else LINE),
                            lw=1.2, zorder=7))
        if sel:
            ax.add_patch(Circle((x + 0.22, H - 5.69), 0.032, facecolor="#FFFFFF",
                                edgecolor="none", zorder=8))
        t(ax, x + 0.42, H - 5.69, lb, size=8.6, color=(NAVY if sel else INK),
          weight=("bold" if sel else "normal"))
    for i, lb in enumerate(["会员服务专员", "招商业务员", "带教"]):
        chip_top(ax, 0.72 + i * 1.42, 6.06, 1.32, 0.38, lb,
                 ("#DCE4EF" if i < 2 else "#F0F2F5"), tc=INK, size=7.6)

    box_top(ax, 0.72, 6.62, 1.30, 0.40, fc=BG, ec=LINE, lw=0.9, r=0.05)
    t(ax, 1.37, H - 6.82, "保存草稿", size=8.0, ha="center", color=MUTED)
    box_top(ax, 2.14, 6.62, 1.30, 0.40, fc=NAVY, ec=NAVY, lw=0, r=0.05)
    t(ax, 2.79, H - 6.82, "提交审核", size=8.0, ha="center", color="#FFFFFF", weight="bold")

    panel(ax, 9.92, 1.06, 5.48, 7.34, "敏感信息提示", fc="#FBF7EF")
    box_top(ax, 10.10, 1.58, 5.12, 0.86, fc="#F6F1F1", ec="#E3C9C9", lw=1.1, r=0.08)
    tt(ax, 10.26, 1.70, "检测到会员联系方式，禁止设为全员", size=8.6, color=RED, weight="bold")
    tt(ax, 10.26, 1.96, "正文含 2 处手机号，已自动打码为 138****0000。", size=7.8, color=INK)
    items = [("公开", "可全员", "制度、通用流程、平台操作指引"),
             ("内部", "指定岗位", "岗位 SOP、话术、报价口径"),
             ("敏感", "指定人", "交接事项、个案处理、临时授权")]
    for i, (lv, scope, desc) in enumerate(items):
        yy = 2.62 + i * 0.92
        box_top(ax, 10.10, yy, 5.12, 0.80, fc=BG, ec=LINE, lw=0.9, r=0.06)
        t(ax, 10.26, H - yy - 0.26, lv, size=8.8, color=NAVY, weight="bold")
        t(ax, 10.90, H - yy - 0.26, scope, size=8.2, color=ACCENT)
        tt(ax, 10.26, yy + 0.34, desc, size=7.8, color=MUTED)
    tt(ax, 10.10, 5.62,
       "禁止入库：身份证号、银行卡号、完整手机号、合同金额明细。\n"
       "必须脱敏：手机号中间四位打码，会员企业名称用会员编号代替。\n"
       "规则：默认最小可见；不确定时先设指定岗位，再由知识管理员评估。",
       size=8.2, color=INK)
    fig.savefig(OUT / "wf-04-visibility.png", facecolor=SOFT2)
    plt.close(fig)


# ---------------------------------------------------------------- 05 状态流转
def wf_state_flow():
    fig, ax = canvas()
    window(ax, "条目状态流转", "5 种状态 · 由系统按规则自动推进")
    states = [("草稿", "作者与知识管理员可见\n不进检索", "作者", GRAY_CHIP),
              ("待审", "等待审核人处理\n48 小时内办结", "审核人", AMBER),
              ("已发布", "进入检索与 AI 引用\n记录版本与发布人", "知识管理员", TEAL),
              ("待复审", "到期前 14 天自动转入\n检索结果标注待复审", "负责人", ACCENT),
              ("已归档", "退出检索与引用\n保留历史与出处", "知识管理员", "#6F7F94")]
    xs = [0.62, 3.66, 6.70, 9.74, 12.78]
    for i, (name, desc, owner, color) in enumerate(states):
        box_top(ax, xs[i], 2.24, 2.62, 1.82, fc=BG, ec=color, lw=1.6, r=0.10)
        box_top(ax, xs[i], 2.24, 2.62, 0.50, fc=color, ec=color, lw=0, r=0.10)
        t(ax, xs[i] + 1.31, H - 2.49, name, size=11, color="#FFFFFF", ha="center", weight="bold")
        tt(ax, xs[i] + 0.16, 2.84, desc, size=7.8, color=INK)
        t(ax, xs[i] + 0.16, H - 3.86, "操作人：" + owner, size=7.4, color=MUTED)
    for i in range(4):
        gx = (xs[i] + 2.62 + xs[i + 1]) / 2.0
        arrow(ax, xs[i] + 2.64, H - 3.15, xs[i + 1] - 0.02, H - 3.15, color=NAVY, lw=1.6)
        ax.add_patch(Circle((gx, H - 2.62), 0.15, facecolor=NAVY, edgecolor="none", zorder=7))
        t(ax, gx, H - 2.62, str(i + 1), size=7.6, color="#FFFFFF", ha="center", weight="bold")
    arrow(ax, xs[1] + 1.31, H - 1.86, xs[0] + 1.31, H - 1.86, color=AMBER, lw=1.2, ls=(0, (4, 3)))
    t(ax, xs[0] + 1.40, H - 1.64, "退回（须写原因）", size=7.6, color=AMBER)
    arrow(ax, xs[3] + 1.31, H - 4.52, xs[2] + 1.31, H - 4.52, color=TEAL, lw=1.2, ls=(0, (4, 3)))
    t(ax, xs[2] + 1.34, H - 4.78, "复审通过（续期）", size=7.6, color=TEAL)
    arrow(ax, xs[4] + 1.31, H - 4.52, xs[0] + 2.30, H - 4.52, color=MUTED, lw=1.2, ls=(0, (4, 3)))
    t(ax, xs[1] + 0.86, H - 4.78, "重建（新建条目并关联原条目）", size=7.6, color=MUTED)

    box_top(ax, 0.62, 5.22, 14.78, 3.02, fc=SOFT, ec=LINE, lw=1.0, r=0.10)
    tt(ax, 0.86, 5.36, "流转编号", size=8.8, color=NAVY, weight="bold")
    legend = ["① 提交审核", "② 审核通过", "③ 有效期临近（14 天）", "④ 逾期或不再适用"]
    for i, lb in enumerate(legend):
        t(ax, 0.86 + i * 3.66, H - 5.70, lb, size=8.0, color=ACCENT)
    tt(ax, 0.86, 5.92, "三条硬规则", size=8.8, color=NAVY, weight="bold")
    rules = ["同一时间只有一名审核人：待审条目被认领后锁定，其他人只读。",
             "已发布条目改正文必须重新走待审，不能边改边被检索。",
             "待复审不是已发布：AI 引用时必须在回答里提示需人工确认。"]
    for i, r in enumerate(rules):
        tt(ax, 0.86, 6.28 + i * 0.44, "· " + r, size=8.4, color=INK)
    tt(ax, 0.86, 7.62, "注：状态由系统按规则自动推进，人工只能触发提交、认领、通过、退回、归档五类动作。",
       size=8.0, color=MUTED)
    fig.savefig(OUT / "wf-05-state-flow.png", facecolor=SOFT2)
    plt.close(fig)


# ---------------------------------------------------------------- 06 复审提醒
def wf_reminder():
    fig, ax = canvas()
    window(ax, "工作台 · 待复审", "到期前 14 天提醒负责人")
    kpis = [("待复审", "12", ACCENT), ("7 天内到期", "3", RED), ("已逾期", "1", "#6F7F94")]
    for i, (k, v, c) in enumerate(kpis):
        box_top(ax, 0.52 + i * 2.60, 1.10, 2.40, 1.00, fc=BG, ec=LINE, lw=1.0, r=0.08)
        t(ax, 0.70 + i * 2.60, H - 1.40, v, size=17, color=c, weight="bold")
        t(ax, 0.70 + i * 2.60, H - 1.86, k, size=8.4, color=MUTED)
    rows = [["会议室预订与取消时限", "许禾", "2026-12-31", "T-14", "已提醒 1 次", "续期"],
            ["场地布展安全须知", "许禾", "2026-12-24", "T-7", "已提醒 2 次", "改写"],
            ["会员权益说明（B 类）", "周远", "2026-12-20", "T-3", "已提醒 3 次", "归档"],
            ["带看迟到与爽约处理", "周远", "2026-12-18", "T-1", "已提醒 3 次", "续期"]]
    dcolor = {"T-14": TEAL, "T-7": AMBER, "T-3": ACCENT, "T-1": RED}
    table(ax, 0.52, 2.42, 9.62,
          ["条目", "负责人", "有效期至", "剩余", "提醒", "处理"],
          rows, [3.30, 1.10, 1.40, 0.90, 1.42, 0.90], row_h=0.54,
          chips={(i, 3): (rows[i][3], dcolor[rows[i][3]]) for i in range(4)})
    box_top(ax, 0.52, 5.10, 9.62, 1.34, fc=BG, ec=LINE, lw=1.0, r=0.08)
    tt(ax, 0.70, 5.24, "负责人三种处理方式", size=8.6, color=NAVY, weight="bold")
    tt(ax, 0.70, 5.56, "续期：内容仍有效，延长有效期，版本号不变　改写：内容需更新，按小改或大改走版本　归档：不再适用，退出检索",
       size=7.9, color=INK)
    tt(ax, 0.70, 5.94, "处理结果写入版本历史；逾期 30 天由知识管理员接管，仍不处理则强制归档。",
       size=7.9, color=MUTED)
    box_top(ax, 0.52, 6.66, 9.62, 1.44, fc="#F2F7F5", ec="#BBD8CE", lw=1.0, r=0.08)
    tt(ax, 0.70, 6.80, "为什么要 14 天而不是当天", size=8.6, color=TEAL, weight="bold")
    tt(ax, 0.70, 7.12, "复审要核对出处是否仍有效、岗位是否调整、口径是否变化，需要找业务方确认；\n留 14 天才能把确认做完，而不是到期当天草率点续期。",
       size=7.9, color=INK)
    panel(ax, 10.34, 1.10, 5.06, 7.20, "提醒规则")
    rules = [("T-14", "首次提醒负责人，抄送知识管理员", TEAL),
             ("T-7", "第二次提醒，工作台显示倒计时", AMBER),
             ("T-1", "第三次提醒，标红", RED),
             ("T+0", "自动转待复审，检索结果加标注", ACCENT),
             ("T+30", "仍未处理，知识管理员接管并强制归档", "#6F7F94")]
    for i, (k, v, c) in enumerate(rules):
        yy = 1.60 + i * 1.10
        chip_top(ax, 10.52, yy, 0.92, 0.42, k, c, size=8.0)
        tt(ax, 11.58, yy + 0.02, v, size=8.4, color=INK)
    box_top(ax, 10.52, 7.16, 4.70, 0.98, fc="#FBF7EF", ec="#E6D6B8", lw=1.0, r=0.08)
    tt(ax, 10.68, 7.28, "提醒走站内信 + 待办，不发外部邮件。", size=8.0, color=AMBER)
    fig.savefig(OUT / "wf-06-review-reminder.png", facecolor=SOFT2)
    plt.close(fig)


# ---------------------------------------------------------------- 07 SOP 版本
def wf_sop_version():
    fig, ax = canvas()
    window(ax, "SOP · 会员入驻回访流程", "版本历史与变更说明")
    panel(ax, 0.52, 1.06, 9.30, 7.34, "版本历史")
    rows = [["v2.0", "2026-09-12", "大改", "回访时限由 3 个工作日改为 7 个自然日；责任岗位增加招商业务员", "知识管理员 + 业务负责人"],
            ["v1.1", "2026-06-03", "小改", "补充节假日顺延说明；修正示例中的错别字", "知识管理员"],
            ["v1.0", "2026-02-18", "首发", "首次发布，整合原 3 份零散通知", "知识管理员"]]
    table(ax, 0.70, 1.62, 8.94,
          ["版本", "日期", "类型", "变更说明", "审批"],
          rows, [0.86, 1.30, 0.86, 4.60, 2.30], row_h=0.70, size=7.8)
    box_top(ax, 0.70, 4.52, 8.94, 0.72, fc=BG, ec=LINE, lw=0.9, r=0.06)
    tt(ax, 0.88, 4.64, "变更说明必填 3 要素：改了什么、为什么改、影响谁。缺一项不允许发布。",
       size=8.4, color=INK)
    box_top(ax, 0.70, 5.44, 8.94, 1.90, fc="#F2F7F5", ec="#BBD8CE", lw=1.0, r=0.08)
    tt(ax, 0.88, 5.58, "发布后自动做的事", size=8.8, color=TEAL, weight="bold")
    tt(ax, 0.88, 5.92,
       "· 版本号递增并冻结旧版本，旧版本只读\n"
       "· 关联待办模板同步到新版本，旧模板标记停用\n"
       "· 大改推送变更通知，小改只通知关注人",
       size=8.2, color=INK)

    panel(ax, 10.02, 1.06, 5.38, 7.34, "小改还是大改")
    box_top(ax, 10.20, 1.58, 2.44, 2.28, fc=BG, ec=TEAL, lw=1.4, r=0.08)
    t(ax, 10.34, H - 1.80, "小改", size=9.4, color=TEAL, weight="bold")
    tt(ax, 10.34, 1.96, "措辞、错别字、链接\n示例更新\n不改变步骤与责任", size=7.8)
    t(ax, 10.34, H - 3.34, "版本 v1.x · 知识管理员审核", size=7.4, color=MUTED)
    box_top(ax, 12.78, 1.58, 2.44, 2.28, fc=BG, ec=ACCENT, lw=1.4, r=0.08)
    t(ax, 12.92, H - 1.80, "大改", size=9.4, color=ACCENT, weight="bold")
    tt(ax, 12.92, 1.96, "步骤增减、责任岗位变化\n时限与口径变化\n新增审批环节", size=7.8)
    t(ax, 12.92, H - 3.34, "版本 v2.0 · 加业务负责人", size=7.4, color=MUTED)
    tt(ax, 10.20, 4.06,
       "判断口诀：员工按旧版做会不会做错？\n"
       "会做错 → 大改；只是读起来更顺 → 小改。\n"
       "拿不准时按大改处理，多通知一次的成本远低于做错一次。",
       size=8.4, color=INK)
    box_top(ax, 10.20, 5.42, 5.02, 1.34, fc="#FBF7EF", ec="#E6D6B8", lw=1.0, r=0.08)
    tt(ax, 10.36, 5.56, "变更通知（大改）", size=8.6, color=AMBER, weight="bold")
    tt(ax, 10.36, 5.90, "发布后 1 小时内推送：站内信、待办、岗位群公告模板；\n含旧版本、新版本、生效时间、需要重做的事项。",
       size=7.8)
    fig.savefig(OUT / "wf-07-sop-version.png", facecolor=SOFT2)
    plt.close(fig)


# ---------------------------------------------------------------- 08 题库审定
def wf_quiz():
    fig, ax = canvas()
    window(ax, "题库 · 题目审定", "AI 生成题目须双审定")
    rows = [["会员入驻后首次回访的时限是？", "MEM-RZ-001", "AI 生成", "待知识管理员", "查看"],
            ["B 类会员续费窗口从何时开始？", "MEM-XF-004", "AI 生成", "待带教", "查看"],
            ["会议室取消需提前多久？", "OPS-HY-002", "人工出题", "已上线", "查看"],
            ["场地布展需提交哪些材料？", "OPS-BZ-006", "AI 生成", "已驳回", "查看"]]
    colors = {"待知识管理员": AMBER, "待带教": ACCENT, "已上线": TEAL, "已驳回": RED}
    table(ax, 0.52, 1.24, 9.90,
          ["题干", "来源条目", "生成方式", "审定状态", "操作"],
          rows, [3.90, 1.60, 1.30, 1.90, 0.90], row_h=0.62, size=8.2,
          chips={(i, 3): (rows[i][3], colors[rows[i][3]]) for i in range(4)})
    box_top(ax, 0.52, 4.30, 9.90, 1.02, fc=BG, ec=LINE, lw=1.0, r=0.08)
    tt(ax, 0.70, 4.44, "为什么必须双审定", size=8.6, color=NAVY, weight="bold")
    tt(ax, 0.70, 4.76, "知识管理员保证题目与条目原文一致，带教保证题目对岗位真的有用；\n两边缺一边，就会出现对不上原文或者考了没人用的题。",
       size=7.9, color=INK)
    box_top(ax, 0.52, 5.54, 9.90, 1.98, fc="#FBF7EF", ec="#E6D6B8", lw=1.0, r=0.08)
    tt(ax, 0.70, 5.68, "抽检规则（每季度）", size=8.6, color=AMBER, weight="bold")
    tt(ax, 0.70, 6.02, "· 抽检比例 20%，覆盖全部来源条目\n· 错题下架，并回溯来源条目是否表述不清\n· 同一来源条目连续两题出错，条目退回待审\n· 抽检结果进入知识管理员月度例会",
       size=8.0, color=INK)

    panel(ax, 10.62, 1.24, 4.78, 7.10, "审定链（不可跳步）")
    steps = [("1", "AI 生成", "从已发布条目出题，标注来源条目编号", NAVY),
             ("2", "知识管理员审", "核对出处、表述、答案是否与条目一致", AMBER),
             ("3", "带教审", "核对岗位适用性与难度，确认可上线", TEAL)]
    for i, (n, name, desc, c) in enumerate(steps):
        yy = 1.70 + i * 1.16
        ax.add_patch(Circle((10.92, H - yy - 0.28), 0.20, facecolor=c, edgecolor="none", zorder=7))
        t(ax, 10.92, H - yy - 0.28, n, size=9.0, color="#FFFFFF", ha="center", weight="bold", z=9)
        t(ax, 11.26, H - yy - 0.18, name, size=9.0, color=c, weight="bold")
        tt(ax, 11.26, yy + 0.30, desc, size=7.8, color=MUTED)
    box_top(ax, 10.80, 5.62, 4.42, 1.10, fc="#F6F1F1", ec="#E3C9C9", lw=1.0, r=0.08)
    tt(ax, 10.96, 5.74, "任一环节驳回 → 回退重做，不得直接上线。", size=8.2, color=RED)
    tt(ax, 10.96, 6.06, "已上线题目每季度抽检 20%，错题下架并回溯来源条目。", size=7.8, color=INK)
    box_top(ax, 10.80, 6.88, 4.42, 1.16, fc="#F2F7F5", ec="#BBD8CE", lw=1.0, r=0.08)
    tt(ax, 10.96, 7.00, "来源条目归档时，关联题目同步下架。", size=8.2, color=TEAL)
    fig.savefig(OUT / "wf-08-quiz-review.png", facecolor=SOFT2)
    plt.close(fig)


# ---------------------------------------------------------------- 09 萃取复核队列
def wf_extract():
    fig, ax = canvas()
    window(ax, "知识萃取 Agent · 复核队列", "AI 输出不得直接对外发送")
    panel(ax, 0.52, 1.10, 2.90, 7.20, "来源")
    src = [("离职访谈", "3 份", True), ("会议纪要", "5 份", False), ("工单对话", "2 份", False)]
    for i, (name, cnt, act) in enumerate(src):
        yy = 1.64 + i * 0.86
        box_top(ax, 0.68, yy, 2.58, 0.72, fc=("#E7EEF6" if act else BG),
                ec=(NAVY if act else LINE), lw=(1.3 if act else 0.9), r=0.06)
        t(ax, 0.84, H - yy - 0.24, name, size=8.8, color=(NAVY if act else INK),
          weight=("bold" if act else "normal"))
        t(ax, 0.84, H - yy - 0.54, cnt, size=7.6, color=MUTED)

    rows = [["离职访谈 03", "会员交接须在离职前 5 个工作日发起", "0.86", "待复核", "林小满"],
            ["会议纪要 07", "带看迟到 15 分钟视为爽约", "0.78", "待复核", "周远"],
            ["会议纪要 05", "布展用电需提前一天报备", "0.71", "已采纳", "许禾"],
            ["离职访谈 01", "季度返点按签约额 3% 结算", "0.62", "已丢弃", "林小满"]]
    colors = {"待复核": AMBER, "已采纳": TEAL, "已丢弃": GRAY_CHIP}
    table(ax, 3.62, 1.24, 8.10,
          ["来源", "抽取内容", "置信度", "状态", "处理人"],
          rows, [1.30, 3.60, 0.86, 1.00, 1.10], row_h=0.62, size=8.0,
          chips={(i, 3): (rows[i][3], colors[rows[i][3]]) for i in range(4)})
    box_top(ax, 3.62, 4.30, 8.10, 1.10, fc=BG, ec=LINE, lw=1.0, r=0.08)
    tt(ax, 3.80, 4.44, "队列规则", size=8.6, color=NAVY, weight="bold")
    tt(ax, 3.80, 4.76, "· 每份材料单次抽取 3 至 5 条，超出部分排入下一批\n· 置信度低于 0.70 默认丢弃，不占人工时间",
       size=7.9, color=INK)
    box_top(ax, 3.62, 5.56, 8.10, 2.42, fc="#FBF7EF", ec="#E6D6B8", lw=1.0, r=0.08)
    tt(ax, 3.80, 5.70, "复核四步（缺一步不能发布）", size=8.6, color=AMBER, weight="bold")
    tt(ax, 3.80, 6.04, "1 补出处：找到制度原文或会议决议编号，找不到就丢弃\n2 补适用岗位：按内容勾选岗位，不默认全员\n3 补有效期：按业务时效设定，最长不超过 12 个月\n4 提交审核：按正常流程走待审，不跳过审核直接发布",
       size=8.0, color=INK)

    panel(ax, 11.92, 1.24, 3.48, 7.06, "红线", fc="#F6F1F1")
    reds = ["进复核队列，任何人不得直接对外发送",
            "AI 不计算金额，涉及费用一律人工核算并签字",
            "发布前必须补出处、适用岗位、有效期",
            "抽取内容默认可见范围：指定人"]
    for i, r in enumerate(reds):
        tt(ax, 12.08, 1.66 + i * 0.96, "· " + r, size=7.8, color=RED)
    box_top(ax, 12.08, 6.06, 3.16, 1.02, fc=BG, ec=LINE, lw=0.9, r=0.06)
    tt(ax, 12.24, 6.18, "置信度低于 0.70 的抽取结果\n默认丢弃，不进人工队列。", size=7.6, color=MUTED)
    fig.savefig(OUT / "wf-09-extract-queue.png", facecolor=SOFT2)
    plt.close(fig)


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="docs/wireframes")
    args = ap.parse_args()
    OUT = pathlib.Path(args.out)
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in [wf_knowledge_list, wf_ai_answer, wf_naming, wf_visibility,
               wf_state_flow, wf_reminder, wf_sop_version, wf_quiz, wf_extract]:
        fn()
        print("wrote", fn.__name__)


OUT = pathlib.Path("docs/wireframes")

if __name__ == "__main__":
    main()