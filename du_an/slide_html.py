"""Bộ vẽ slide HTML: một tệp duy nhất, mở bằng trình duyệt, in được ra PDF. Kích thước trang 720 x 405."""
import base64
import html
import io
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from numbers_v2 import tokens

ROOT = Path(__file__).resolve().parent
NAME = "slide_v2"
NAVY, GREEN, GREEN2, ORANGE, BLUE, LILAC, YELLOW = "263F6C", "D9EAD3", "5DB044", "FFAB40", "CFE0F5", "D9D2E9", "FFF9D6"
ACC = {"b": "4285F4", "g": "4C9A36", "o": "E08A1B", "r": "C9531D", "n": NAVY, "k": "222222", "m": "6B7280"}
plt.rcParams["mathtext.fontset"] = "cm"
T = tokens()
PAGES = []


class PP_ALIGN: LEFT, CENTER, RIGHT = "left", "center", "right"
class MSO_ANCHOR: TOP, MIDDLE = "flex-start", "center"
class MSO_SHAPE: RECTANGLE, ROUNDED_RECTANGLE, OVAL = "rect", "round", "oval"


def uri(b, kind="png"): return f"data:image/{kind};base64," + base64.b64encode(b).decode()


def rich(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\{(\w)\|(.+?)\}", lambda m: f'<b style="color:#{ACC[m[1]]}">{m[2]}</b>', t)
    t = re.sub(r"\^\((\w+)\)", r"<sup>\1</sup>", t)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)


class S:
    def __init__(s, no=None, title=None, sub=None, notes="", layout=""):
        s.h, s.svg, s.notes, s.title = [], [], notes.strip(), title or ""
        PAGES.append(s); s.first = len(PAGES) == 1
        if title:
            s.text(no or "", 4, 15, 46, 26, 16, bold=True, align="right"); s.rect(54, 20, 3, 37 if sub else 21, NAVY, line=None)
            s.text(title, 64, 15, 460, 26, 16, bold=True, align="left", m=0)
        if sub: s.text(sub, 64, 37, 520, 22, 12.5, align="left", m=0)

    def logos_title(s):
        for i, x in enumerate((34, 110)): s.h.append(f'<img alt="Logo" src="{uri((ROOT / f"figures/logo{i}.png").read_bytes())}" style="left:{x}px;top:28px;width:57px;height:57px">')

    def _div(s, x, y, w, h, t, size, color, bold, align, anchor, css="", italic=False, gap=0, m=3):
        ps = "".join(f'<p style="margin:0 0 {gap}px">{rich(l) or "&nbsp;"}</p>' for l in (t or "").split("\n")) if t else ""
        s.h.append(f'<div style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;font-size:{size}px;color:#{color};text-align:{align};justify-content:{anchor};padding:0 {m}px;{"font-weight:700;" if bold else ""}{"font-style:italic;" if italic else ""}{css}">{ps}</div>')

    def rect(s, x, y, w, h, fill, t=None, size=11, line="595959", color="000000", bold=False, shape="rect", dash=False, lw=.75, r=None, align="center", anchor="center", gap=0, m=3):
        rad = "50%" if shape == "oval" else f"{(r if r is not None else .16) * min(w, h):.1f}px" if shape == "round" else "0"
        css = f"border-radius:{rad};" + (f"background:#{fill};" if fill else "") + (f"border:{lw}px {'dashed' if dash else 'solid'} #{line};" if line else "")
        s._div(x, y, w, h, t, size, color, bold, align, anchor, css, gap=gap, m=m)

    def box(s, x, y, w, h, t, fill=GREEN, **k):
        k.setdefault("r", .14); s.rect(x, y, w, h, fill, t, shape="round", **k)

    def group(s, x, y, w, h, t, r=.08):
        s.rect(x, y, w, h, None, shape="round", dash=True, lw=1.25, r=r)
        if t: s.text(t, x - 25, y - 18, w + 50, 17, 11, bold=True)

    def text(s, t, x, y, w, h, size=12, color=NAVY, bold=False, align="center", anchor="center", italic=False, gap=0, m=3):
        s._div(x, y, w, h, t, size, color, bold, align, anchor, "", italic, gap, m)

    def bullets(s, items, x, y, w, h, size=12.5, gap=7, anchor=None):
        li = "".join(f'<li style="margin-bottom:{gap}px;margin-left:{16 if t.startswith(" ") else 0}px">{rich(t.strip())}</li>' for t in items)
        s.h.append(f'<ul style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;font-size:{size}px;color:#{NAVY}">{li}</ul>')

    def _line(s, x1, y1, x2, y2, dash, color, w, end, start=False):
        s.svg.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#{color}" stroke-width="{w}"' + (' stroke-dasharray="4 3"' if dash else "")
                     + (f' marker-end="url(#m{color})"' if end else "") + (f' marker-start="url(#m{color})"' if start else "") + "/>")

    def arrow(s, x1, y1, x2, y2, dash=False, color="595959", w=1.0, both=False): s._line(x1, y1, x2, y2, dash, color, w, True, both)

    def elbow(s, pts, dash=True):
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])): s._line(*a, *b, dash, "595959", 1, i == len(pts) - 2)

    def pic(s, f, x, y, w=None, h=None, box=None, alt=""):
        im = Image.open(f).convert("RGB"); a = im.width / im.height
        w, h = (box[0], box[0] / a) if box[0] / a <= box[1] else (box[1] * a, box[1]); x += (box[0] - w) / 2; y += (box[1] - h) / 2
        if im.width > 1800: im = im.resize((1800, int(1800 / a)), Image.LANCZOS)
        b = io.BytesIO(); im.quantize(256).save(b, "PNG", optimize=True)
        s.h.append(f'<img alt="{html.escape(alt)}" src="{uri(b.getvalue())}" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px">')

    def eq(s, tex, x, y, w, h, size=13, frame=True, title=None, dash=False):
        if title: s.text(title, x, y - 17, w, 16, 10.5, bold=True)
        if frame: s.rect(x, y, w, h, "FFFFFF", shape="round", r=.12, dash=dash)
        L = []
        for t in tex:
            fig = plt.figure(figsize=(.1, .1)); fig.text(0, 0, f"${t}$", fontsize=size, color="#111111"); b = io.BytesIO()
            fig.savefig(b, format="svg", bbox_inches="tight", pad_inches=.02, transparent=True); plt.close(fig)
            v = b.getvalue().decode(); L.append((b.getvalue(), *(float(z) for z in re.search(r'width="([\d.]+)pt" height="([\d.]+)pt"', v).groups()), t))
        k = min(1.15, (w - 12) / max(a[1] for a in L), (h - 8) / (sum(a[2] for a in L) + 5 * (len(L) - 1)))
        yy = y + (h - sum(a[2] * k for a in L) - 5 * (len(L) - 1)) / 2
        for b, ww, hh, t in L:
            s.h.append(f'<img alt="{html.escape(t)}" src="{uri(b, "svg+xml")}" style="left:{x + (w - ww * k) / 2:.1f}px;top:{yy:.1f}px;width:{ww * k:.1f}px;height:{hh * k:.1f}px">'); yy += hh * k + 5

    def table(s, rows, x, y, w, colw, rowh=24, size=10.5, hl=(), left=(0,), head=True):
        tot = sum(colw); out = "".join(f'<col style="width:{100 * c / tot:.2f}%">' for c in colw)
        for i, r in enumerate(rows):
            tag = "th" if i == 0 and head else "td"; bg = LILAC if tag == "th" else YELLOW if i % 2 == 0 else "FFFFFF"
            out += f'<tr style="height:{rowh}px;background:#{bg};{"font-weight:700;" if i in hl else ""}">' + "".join(
                f'<{tag} style="text-align:{"left" if j in left else "center"}">' + rich(re.sub(r"(?<!\*)\*(?!\*)", "", str(v))).replace("\n", "<br>") + f"</{tag}>" for j, v in enumerate(r)) + "</tr>"
        s.h.append(f'<table style="left:{x}px;top:{y}px;width:{w}px;font-size:{size}px">{out}</table>')

    def flow(s, names, active, x=32, y=92, w=656, h=78, title=None, bh=46):
        s.group(x, y, w, h, title, r=.14); k = len(names); gap = 22; bw = (w - 28 - gap * (k - 1)) / k; c = []
        for i, t in enumerate(names):
            xx = x + 14 + i * (bw + gap); on = i in active
            s.box(xx, y + (h - bh) / 2, bw, bh, t, fill=ORANGE if on else GREEN, size=10.5, bold=on); c.append(xx + bw / 2)
            if i < k - 1: s.arrow(xx + bw, y + h / 2, xx + bw + gap, y + h / 2)
        return c, y + (h + bh) / 2


CSS = """*{box-sizing:border-box}html,body{margin:0;background:#dfe3ea;font-family:'Be Vietnam Pro','Segoe UI',Arial,sans-serif}
.pg{position:relative;width:720px;height:405px;background:#fff;overflow:hidden}
.pg>div,.pg>img,.pg>ul,.pg>table,.pg>svg{position:absolute}.pg>div{display:flex;flex-direction:column;line-height:1.32}
.pg>ul{margin:0;padding:0 0 0 18px;list-style:none;line-height:1.42}.pg li{position:relative}.pg li:before{content:"-";position:absolute;left:-13px}
.pg>table{border-collapse:collapse;table-layout:fixed;color:#263F6C;line-height:1.25}.pg th,.pg td{border:.75px solid #9aa0ac;padding:1px 6px}
.pg p{white-space:pre-wrap}.pg sup{font-size:.72em;line-height:0}.pg>svg{left:0;top:0;width:720px;height:405px;pointer-events:none}.bar{left:0;top:386px;width:720px;height:19px;background:#263F6C;color:#fff;font-size:11px;font-weight:700;padding:0 8px!important;flex-direction:row!important;align-items:center;justify-content:space-between}
.wrap{position:relative}@media screen{body.one{overflow:hidden;height:100vh;display:flex;align-items:center;justify-content:center;background:#101623}body.one .wrap{display:none}body.one .wrap.on{display:block}
body.all{padding:18px;display:flex;flex-wrap:wrap;gap:16px;justify-content:center}body.all .wrap{box-shadow:0 1px 6px #0003;cursor:pointer}.pg{transform-origin:0 0}
#n{position:fixed;left:0;right:0;bottom:0;max-height:34vh;overflow:auto;background:#fffef4;border-top:3px solid #263F6C;padding:12px 24px;font-size:17px;line-height:1.5;display:none;color:#222}#n.on{display:block}
#h{position:fixed;right:10px;top:8px;font-size:12px;color:#fff;background:#263F6Ccc;padding:5px 10px;border-radius:6px;transition:opacity .4s}}
@media print{@page{size:720px 405px;margin:0}html,body{background:#fff}#n,#h{display:none}.wrap{width:720px!important;height:405px!important;break-after:page;break-inside:avoid}.pg{transform:none!important}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}"""
JS = """const W=[...document.querySelectorAll('.wrap')],B=document.body,N=document.getElementById('n');let i=Math.max(0,(parseInt(location.hash.slice(1))||1)-1),all=false,nt=false;
function fit(){const one=!all,s=one?Math.min(innerWidth/720,(innerHeight-(nt?innerHeight*.34:0))/405):Math.min(1,(innerWidth-60)/720)*.62;W.forEach(w=>{w.style.width=720*s+'px';w.style.height=405*s+'px';w.firstElementChild.style.transform='scale('+s+')'})}
function go(k){i=Math.min(W.length-1,Math.max(0,k));W.forEach((w,j)=>w.classList.toggle('on',j==i));N.textContent=W[i].dataset.n;history.replaceState(0,'','#'+(i+1));fit()}
function mode(a){all=a;B.className=a?'all':'one';N.classList.toggle('on',nt&&!a);go(i);if(a)W[i].scrollIntoView({block:'center'})}
W.forEach((w,j)=>w.onclick=e=>{if(all){mode(false);go(j)}else go(i+(e.clientX<innerWidth/3?-1:1))});
onkeydown=e=>{const k=e.key;if(['ArrowRight','PageDown',' ','Enter'].includes(k)){go(i+1);e.preventDefault()}else if(['ArrowLeft','PageUp','Backspace'].includes(k))go(i-1);else if(k=='Home')go(0);else if(k=='End')go(W.length-1);else if(k=='o'||k=='O')mode(!all);else if(k=='n'||k=='N'){nt=!nt;N.classList.toggle('on',nt&&!all);fit()}else if(k=='f'||k=='F')document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()};
onresize=fit;mode(false);setTimeout(()=>document.getElementById('h').style.opacity=0,6000)"""


def finish(out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    face = (ROOT / "fonts/font.css").read_text(encoding="utf-8")
    lg = [uri((ROOT / f"figures/logo{i}.png").read_bytes()) for i in (0, 1)]; pg = []
    for k, s in enumerate(PAGES, 1):
        body = "".join(s.h)
        if not s.first: body += "".join(f'<i class="lg l{i}" role="img" aria-label="Logo"></i>' for i in (0, 1))
        cs = sorted(set(re.findall(r"#m(\w{6})", "".join(s.svg))))
        defs = "".join(f'<marker id="m{c}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" markerUnits="userSpaceOnUse" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#{c}"/></marker>' for c in cs)
        svg = f'<svg viewBox="0 0 720 405"><defs>{defs}</defs>{"".join(s.svg)}</svg>' if s.svg else ""
        pg.append(f'<section class="wrap" data-n="{html.escape(s.notes)}"><div class="pg">{body}{svg}<div class="bar"><span>VNU UET - Faculty of Information Technology</span><span>{k}</span></div></div></section>')
    lgc = ".lg{position:absolute;top:12px;width:45px;height:45px;background-size:contain;background-repeat:no-repeat}" + "".join(f".l{i}{{left:{x}px;background-image:url({lg[i]})}}" for i, x in ((0, 602), (1, 662)))
    doc = f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Học liên tục thói quen của từng cư dân trong nhà thông minh nhiều người</title><style>{face}{CSS}{lgc}</style></head><body class="one">{"".join(pg)}<div id="n"></div><div id="h">← → chuyển trang · O xem tất cả · N lời thuyết trình · F toàn màn hình</div><script>{JS}</script></body></html>'
    f = out / f"{NAME}.html"; f.write_text(doc, encoding="utf-8"); print("slide:", len(PAGES), f, round(f.stat().st_size / 1e6, 1), "MB")
