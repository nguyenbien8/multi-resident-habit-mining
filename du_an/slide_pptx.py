"""Bộ vẽ PowerPoint (để dành, chỉ dùng khi cần bản pptx)."""
import io
import json
import re
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Pt
from lxml import etree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from numbers_v2 import n, rec_table, tokens, R as RES, HM
import pandas as pd

ROOT = Path(__file__).resolve().parent
TPL, OUT = Path(sys.argv[1]), Path(sys.argv[2])
NAME = "slide_du_an_khoa_hoc_v2"
NAVY, GREEN, GREEN2, ORANGE, BLUE, LILAC, YELLOW = "263F6C", "D9EAD3", "5DB044", "FFAB40", "CFE0F5", "D9D2E9", "FFF9D6"
ACC = {"b": "4285F4", "g": "5DB044", "o": "F29D30", "r": "C9531D", "n": NAVY, "k": "222222", "m": "6B7280"}
FONT = "Be Vietnam Pro"
plt.rcParams["mathtext.fontset"] = "cm"

prs = Presentation(TPL)
LAY = {l.name: l for l in prs.slide_layouts}
logos = [(s.image.blob, s.left, s.top, s.width, s.height) for s in prs.slides[0].shapes if s.shape_type == 13]
ids = prs.slides._sldIdLst
for x in list(ids):
    prs.part.drop_rel(x.rId); ids.remove(x)
T = tokens()


def rgb(h): return RGBColor.from_string(h)


def runs(p, t, size, color=NAVY, bold=False, italic=False):
    """Cú pháp: **đậm**, {o|chữ màu cam đậm}."""
    for seg in re.split(r"(\*\*.+?\*\*|\{\w\|.+?\})", t):
        if not seg: continue
        b, c = bold, color
        if seg.startswith("**"): seg, b = seg[2:-2], True
        elif m := re.match(r"\{(\w)\|(.+)\}", seg): c, seg, b = ACC[m[1]], m[2], True
        r = p.add_run(); r.text = seg; f = r.font
        f.name, f.size, f.bold, f.italic, f.color.rgb = FONT, Pt(size), b, italic, rgb(c)


def fill_tf(tf, t, size, color=NAVY, bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, italic=False, gap=0, m=3):
    tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Pt(m); tf.margin_top = tf.margin_bottom = Pt(2)
    for i, ln in enumerate(t.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(gap)
        runs(p, ln, size, color, bold, italic)


class S:
    """Một trang slide."""

    def __init__(s, no=None, title=None, sub=None, notes="", layout="TITLE_AND_BODY"):
        s.s = prs.slides.add_slide(LAY[layout]); ph = list(s.s.placeholders)
        keep = False
        for h in ph:
            if title and h.placeholder_format.idx == 0:
                h.left, h.top, h.width, h.height = map(Pt, (57, 17, 480, 26)); h.text_frame.clear()
                fill_tf(h.text_frame, title, 16, bold=True, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, m=7); keep = True
            else: h._element.getparent().remove(h._element)
        if title:
            s.text(no or "", 4, 17, 50, 26, 16, bold=True, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.TOP, m=6)
            s.rect(54, 25, 3, 37 if sub else 21, NAVY, line=None)
        if sub: s.text(sub, 57, 42, 520, 24, 13, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, m=7)
        s.s.notes_slide.notes_text_frame.text = notes.strip()

    def rect(s, x, y, w, h, fill, t=None, size=11, line="595959", color="000000", bold=False, shape=MSO_SHAPE.RECTANGLE, dash=False, lw=.75, r=None, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, gap=0, m=3):
        q = s.s.shapes.add_shape(shape, *map(Pt, (x, y, w, h)))
        if fill: q.fill.solid(); q.fill.fore_color.rgb = rgb(fill)
        else: q.fill.background()
        if line: q.line.color.rgb = rgb(line); q.line.width = Pt(lw)
        else: q.line.fill.background()
        if dash: q.line.dash_style = 4
        if r is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE: q.adjustments[0] = r
        st = q._element.find(qn("p:style"))
        if st is not None: q._element.remove(st)
        if t: fill_tf(q.text_frame, t, size, color, bold, align, anchor, gap=gap, m=m)
        return q

    def box(s, x, y, w, h, t, fill=GREEN, **k):
        k.setdefault("r", .14); return s.rect(x, y, w, h, fill, t, shape=MSO_SHAPE.ROUNDED_RECTANGLE, **k)

    def group(s, x, y, w, h, t, r=.08):
        s.rect(x, y, w, h, None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, dash=True, lw=1.25, r=r)
        if t: s.text(t, x, y - 18, w, 17, 11, bold=True)

    def text(s, t, x, y, w, h, size=12, color=NAVY, bold=False, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, italic=False, gap=0, m=3):
        q = s.s.shapes.add_textbox(*map(Pt, (x, y, w, h))); fill_tf(q.text_frame, t, size, color, bold, align, anchor, italic, gap, m); return q

    def bullets(s, items, x, y, w, h, size=12.5, gap=7, anchor=MSO_ANCHOR.TOP):
        q = s.s.shapes.add_textbox(*map(Pt, (x, y, w, h))); tf = q.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
        for i, t in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); lv = len(t) - len(t.lstrip(" ")); t = t.strip()
            ppr = p._p.get_or_add_pPr(); ppr.set("marL", str(int(12700 * (17 + 9 * lv)))); ppr.set("indent", str(-12700 * 15))
            b = etree.SubElement(ppr, qn("a:buChar")); b.set("char", "-")
            p.space_after = Pt(gap); p.line_spacing = 1.08; runs(p, t, size - (1 if lv else 0))
        return q

    def arrow(s, x1, y1, x2, y2, dash=False, color="595959", w=1.0, both=False):
        c = s.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *map(Pt, (x1, y1, x2, y2))); c.line.color.rgb = rgb(color); c.line.width = Pt(w)
        if dash: c.line.dash_style = 4
        ln = c.line._get_or_add_ln()
        if both: e = etree.SubElement(ln, qn("a:headEnd")); e.set("type", "triangle")
        e = etree.SubElement(ln, qn("a:tailEnd")); e.set("type", "triangle")

    def elbow(s, pts, dash=True):
        for a, b in zip(pts[:-2], pts[1:-1]):
            c = s.s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *map(Pt, (*a, *b))); c.line.color.rgb = rgb("595959"); c.line.width = Pt(1)
            if dash: c.line.dash_style = 4
        s.arrow(*pts[-2], *pts[-1], dash=dash)

    def pic(s, f, x, y, w=None, h=None, box=None, alt=""):
        im = Image.open(f); a = im.width / im.height
        if box: w, h = (box[0], box[0] / a) if box[0] / a <= box[1] else (box[1] * a, box[1]); x += (box[0] - w) / 2; y += (box[1] - h) / 2
        q = s.s.shapes.add_picture(str(f), *map(Pt, (x, y)), Pt(w) if w else None, Pt(h) if h else None)
        q._element.nvPicPr.cNvPr.set("descr", alt); return q

    def eq(s, tex, x, y, w, h, size=13, frame=True, title=None, dash=False):
        """Khung công thức; mỗi dòng trong ``tex`` là một công thức."""
        if title: s.text(title, x, y - 17, w, 16, 10.5, bold=True)
        if frame: s.rect(x, y, w, h, "FFFFFF", shape=MSO_SHAPE.ROUNDED_RECTANGLE, r=.12, dash=dash)
        L = []
        for t in tex:
            fig = plt.figure(figsize=(.1, .1)); fig.text(0, 0, f"${t}$", fontsize=size, color="#111111"); b = io.BytesIO()
            fig.savefig(b, dpi=400, bbox_inches="tight", pad_inches=.02, transparent=True); plt.close(fig); b.seek(0)
            im = Image.open(b); L.append((b, im.width * 72 / 400, im.height * 72 / 400, t))
        k = min(1, (w - 10) / max(a[1] for a in L), (h - 6) / (sum(a[2] for a in L) + 5 * (len(L) - 1)))
        tot = sum(a[2] * k for a in L) + 5 * (len(L) - 1); yy = y + (h - tot) / 2
        for b, ww, hh, t in L:
            b.seek(0); q = s.s.shapes.add_picture(b, Pt(x + (w - ww * k) / 2), Pt(yy), Pt(ww * k), Pt(hh * k)); q._element.nvPicPr.cNvPr.set("descr", "Công thức: " + t); yy += hh * k + 5

    def table(s, rows, x, y, w, colw, rowh=24, size=10.5, hl=(), left=(0,), head=True):
        g = s.s.shapes.add_table(len(rows), len(rows[0]), Pt(x), Pt(y), Pt(w), Pt(rowh * len(rows))); t = g.table
        g._element.find(".//" + qn("a:tblPr")).attrib.clear()
        sid = g._element.find(".//" + qn("a:tableStyleId"))
        if sid is not None: sid.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"
        for i, c in enumerate(colw): t.columns[i].width = Pt(w * c / sum(colw))
        for i, r in enumerate(rows):
            t.rows[i].height = Pt(rowh)
            for j, v in enumerate(r):
                c = t.cell(i, j); c.fill.solid(); c.fill.fore_color.rgb = rgb(LILAC if i == 0 and head else (YELLOW if i % 2 == 0 else "FFFFFF"))
                fill_tf(c.text_frame, str(v).replace("*Nhãn", "Nhãn").replace("trên)*", "trên)"), size, NAVY, bold=(i == 0 and head) or i in hl, align=PP_ALIGN.LEFT if j in left else PP_ALIGN.CENTER)
                c.vertical_anchor = MSO_ANCHOR.MIDDLE; c.margin_left = c.margin_right = Pt(5); c.margin_top = c.margin_bottom = Pt(1.5)

    def flow(s, names, active, x=32, y=92, w=656, h=78, title=None, bh=46):
        """Hàng các bước trong khung nét đứt; trả về tâm đáy của bước đang nói."""
        s.group(x, y, w, h, title, r=.14); k = len(names); gap = 22; bw = (w - 28 - gap * (k - 1)) / k; c = []
        for i, t in enumerate(names):
            xx = x + 14 + i * (bw + gap); on = i in active
            s.box(xx, y + (h - bh) / 2, bw, bh, t, fill=ORANGE if on else GREEN, size=10.5, bold=on); c.append(xx + bw / 2)
            if i < k - 1: s.arrow(xx + bw, y + h / 2, xx + bw + gap, y + h / 2)
        return c, y + (h + bh) / 2




def finish():
    cp = prs.core_properties; cp.author = "Nguyễn Văn Biển"; cp.last_modified_by = "Nguyễn Văn Biển"; cp.title = "Học liên tục thói quen của từng cư dân trong nhà thông minh nhiều người"; cp.comments = cp.keywords = cp.subject = ""
    OUT.mkdir(parents=True, exist_ok=True); f = (OUT / f"{NAME}.pptx").resolve(); prs.save(f)
    ps = f"""$p = New-Object -ComObject PowerPoint.Application
    try {{ $d = $p.Presentations.Open('{f}', $true, $false, $false); $d.SaveAs('{f.with_suffix('.pdf')}', 32); "slides: " + $d.Slides.Count; $d.Close() }} finally {{ $p.Quit() }}"""
    q = OUT / "_p.ps1"; q.write_text(ps, encoding="utf-8-sig"); r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(q)], capture_output=True, text=True); print(r.stdout, r.stderr[-800:]); q.unlink()

