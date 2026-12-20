"""Dựng báo cáo: markdown -> docx (định dạng theo quy định khóa luận UET) -> PDF bằng Word.

Chạy: PYTHONPATH=src python du_an/build_report.py [thư mục xuất]
Bảng số liệu được sinh từ results_v2/, không gõ tay.
"""
import copy
import json
import re
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from numbers_v2 import tokens
from refs import REFS

ROOT = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build"
NAME = "bao_cao_du_an_khoa_hoc_v2"
TITLE = "NGHIÊN CỨU PHƯƠNG PHÁP HỌC LIÊN TỤC THÓI QUEN SINH HOẠT CỦA TỪNG CƯ DÂN TRONG NHÀ THÔNG MINH NHIỀU NGƯỜI"
ABBR = [("ADWIN", "Adaptive Windowing: bộ phát hiện trôi khái niệm bằng cửa sổ thích nghi"),
        ("ARF", "Adaptive Random Forest: rừng ngẫu nhiên thích nghi"),
        ("ARI", "Adjusted Rand Index: chỉ số Rand hiệu chỉnh"),
        ("CASAS", "Center for Advanced Studies in Adaptive Systems: nhóm nghiên cứu và bộ dữ liệu nhà thông minh"),
        ("CPD", "Change Point Detection: phát hiện điểm thay đổi"),
        ("GRU", "Gated Recurrent Unit: mạng hồi quy có cổng"),
        ("LED", "Tập hợp bộ phát hiện trôi có trọng số trong luận án của Chen"),
        ("LLCS", "Life-long Learning Cell Structures: cấu trúc ô học suốt đời"),
        ("MT", "Môi trường (trong dữ liệu mô phỏng)"),
        ("PAM", "Pattern Adaptation Miner: thành phần thích nghi của hệ thống CASAS"),
        ("PHCL", "Per-resident Habit Continual Learning: kiến trúc do dự án đề xuất"),
        ("R1, R2", "Cư dân thứ nhất, cư dân thứ hai"),
        ("TN", "Thí nghiệm")]


def number(text):
    """Đánh số chương, mục, hình, bảng, công thức; thay tham chiếu và trích dẫn."""
    cites = sorted(REFS, key=lambda k: REFS[k][0].lower().replace("ž", "z"))
    used = {k for m in re.findall(r"\[((?:@\w+(?:;\s*)?)+)\]", text) for k in re.findall(r"@(\w+)", m)}
    assert used <= set(cites), used - set(cites)
    no = {k: i + 1 for i, k in enumerate(c for c in cites if c in used)}
    lab, out, c, s, u, cnt, code = {}, [], 0, 0, 0, {}, False

    def tag(kind, key):
        cnt[(kind, c)] = cnt.get((kind, c), 0) + 1
        lab[f"{kind}:{key}"] = f"{c}.{cnt[(kind, c)]}"
        return lab[f"{kind}:{key}"]

    for ln in text.split("\n"):
        if ln.startswith("```"):
            code = not code
        elif not code:
            if m := re.match(r"(#{1,3}) (.*)", ln):
                h, t = len(m[1]), m[2]
                if "{.unnumbered}" in t or c is None:
                    ln = f"{m[1]} {t.replace('{.unnumbered}', '').strip()}"
                    if h == 1: c = "PL"
                elif h == 1: c, s, u = c + 1, 0, 0; ln = f"# Chương {c}. {t}"
                elif h == 2: s, u = s + 1, 0; ln = f"## {c}.{s}. {t}"
                else: u += 1; ln = f"### {c}.{s}.{u}. {t}"
            elif m := re.match(r"!\[(.*)\]\((.*?)\)\{#fig:(\w+)(.*)\}", ln):
                ln = f"![**Hình {tag('fig', m[3])}.** {m[1]}]({m[2]}){{{m[4].strip()}}}"
            elif m := re.match(r"Table: (.*) \{#tbl:(\w+)\}", ln):
                n = tag("tbl", m[2]) if c != "PL" else None
                if n is None:
                    cnt["pl"] = cnt.get("pl", 0) + 1; lab[f"tbl:{m[2]}"] = n = f"P.{cnt['pl']}"
                ln = f"Table: **Bảng {n}.** {m[1]}"
            ln = re.sub(r"\{#eq:(\w+)\}", lambda m: f"EQNUM({tag('eq', m[1])})", ln)
        out.append(ln)
    t = "\n".join(out)
    nm = {"fig": "Hình ", "tbl": "Bảng ", "eq": ""}
    t = re.sub(r"\[\[(fig|tbl|eq):(\w+)\]\]", lambda m: f"{nm[m[1]]}" + (f"({lab[m[1] + ':' + m[2]]})" if m[1] == "eq" else lab[f"{m[1]}:{m[2]}"]), t)
    t = re.sub(r"\[((?:@\w+(?:;\s*)?)+)\]", lambda m: "\\[" + ", ".join(map(str, sorted(no[k] for k in re.findall(r"@(\w+)", m[1])))) + "\\]", t)
    refs = "# Tài liệu tham khảo\n\n" + "\n\n".join(f"::: {{custom-style=\"TaiLieu\"}}\n\\[{i}\\] {REFS[k][1]}\n:::" for k, i in no.items())
    return t, refs


def pandoc(md, dst):
    f = OUT / "_tmp.md"; f.write_text(md, encoding="utf-8")
    subprocess.run(["pandoc", str(f), "-f", "markdown+pipe_tables-smart-auto_pandoc_attributes" if False else "markdown-smart", "-t", "docx", "--columns=30",
                    f"--resource-path={ROOT}", "-o", str(dst)], check=True)
    f.unlink()


def font(st, size, bold=None, italic=None, color="000000", name="Times New Roman"):
    st.font.name, st.font.size = name, Pt(size)
    rp = st.element.get_or_add_rPr(); rf = rp.find(qn("w:rFonts"))
    for a in ("ascii", "hAnsi", "eastAsia", "cs"): rf.set(qn(f"w:{a}"), name)
    for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
        if rf.get(qn(f"w:{a}")): del rf.attrib[qn(f"w:{a}")]
    if bold is not None: st.font.bold = bold
    if italic is not None: st.font.italic = italic
    st.font.color.rgb = RGBColor.from_string(color)


def para(st, before=0, after=6, line=1.3, indent=0, align=AL.JUSTIFY, left=0, keep=False):
    p = st.paragraph_format
    p.space_before, p.space_after, p.line_spacing = Pt(before), Pt(after), line
    p.first_line_indent, p.left_indent, p.alignment, p.keep_with_next = Cm(indent), Cm(left), align, keep


def field(p, code):
    for t, v in (("begin", None), (None, code), ("separate", None), ("txt", "…"), ("end", None)):
        r = p.add_run()
        if t in ("begin", "separate", "end"):
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t)
        elif t == "txt":
            r.text = v; continue
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = v
        r._r.append(e)


def shade(cell, hexa):
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:fill"), hexa); cell._tc.get_or_add_tcPr().append(s)


def style_tables(d):
    for t in d.tables:
        t.style = None; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        pr = t._tbl.tblPr
        for b in pr.findall(qn("w:tblBorders")): pr.remove(b)
        b = OxmlElement("w:tblBorders")
        for e in ("top", "left", "bottom", "right", "insideH", "insideV"):
            x = OxmlElement(f"w:{e}")
            for k, v in (("val", "single"), ("sz", "4"), ("space", "0"), ("color", "7F8794")): x.set(qn(f"w:{k}"), v)
            b.append(x)
        pr.append(b)
        for i, r in enumerate(t.rows):
            trp = r._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trp.append(cs)
            for c in r.cells:
                for p in c.paragraphs:
                    al = p.alignment
                    p.style = d.styles["OBang"]
                    if al is not None: p.alignment = al
                    if i < len(t.rows) - 1 and len(t.rows) <= 9: p.paragraph_format.keep_with_next = True
                    if i == 0:
                        for q in p.runs: q.font.bold = True
                if i == 0: shade(c, "E3E9F4")
            if i == 0:
                for h in trp.findall(qn("w:tblHeader")): trp.remove(h)
                h = OxmlElement("w:tblHeader"); h.set(qn("w:val"), "true"); trp.append(h)
            if i and "PHCL" in r.cells[0].text[:4] and len(t.columns) >= 4 and "không" not in r.cells[0].text and "," not in r.cells[0].text:
                for c in r.cells:
                    shade(c, "F3F6FB")


def equations(d):
    """Đưa số công thức về lề phải bằng cơ chế '#' của Word."""
    M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
    m = lambda t: f"{{{M}}}{t}"
    for p in d.paragraphs:
        k = re.search(r"EQNUM\((.*?)\)", p.text)
        if not k: continue
        prev = p._p.getprevious()
        om = prev.find(".//" + m("oMath"))
        nx = p._p.getnext()
        rest = re.sub(r"EQNUM\(.*?\)\s*", "", p.text)
        assert not rest, rest
        p._p.getparent().remove(p._p)
        arr = OxmlElement("m:eqArr"); pr = OxmlElement("m:eqArrPr"); md = OxmlElement("m:maxDist"); md.set(m("val"), "1"); pr.append(md); arr.append(pr)
        e = OxmlElement("m:e")
        for ch in list(om): e.append(ch)
        rr = OxmlElement("m:r"); tt = OxmlElement("m:t"); tt.text = f"#({k[1]})"; rr.append(tt); e.append(rr)
        arr.append(e); om.append(arr)
        ind = prev.get_or_add_pPr(); z = OxmlElement("w:ind"); z.set(qn("w:firstLine"), "0"); ind.append(z)


def new_styles(d):
    S = d.styles
    for n, base in (("OBang", "Normal"), ("KyTen", "Normal"), ("TaiLieu", "Normal"), ("DauTrang", "Normal"), ("TomTat", "Normal")):
        if n not in [x.name for x in S]: S.add_style(n, 1)
        S[n].base_style = S[base]
    for x in S:
        if x.type == 1 and x.name not in ("Normal",): pass
    font(S["Normal"], 13); para(S["Normal"], after=6)
    for n in ("Body Text", "First Paragraph"):
        font(S[n], 13); para(S[n], indent=1)
    font(S["Compact"], 13); para(S["Compact"], after=3)
    font(S["OBang"], 11); para(S["OBang"], before=2, after=2, line=1.05, align=AL.LEFT)
    font(S["KyTen"], 13); para(S["KyTen"], align=AL.CENTER, left=7.5, after=3)
    font(S["TaiLieu"], 13); para(S["TaiLieu"], after=6, left=1); S["TaiLieu"].paragraph_format.first_line_indent = Cm(-1)
    font(S["DauTrang"], 14, bold=True); para(S["DauTrang"], align=AL.CENTER, after=14)
    font(S["TomTat"], 12); para(S["TomTat"], line=1.25, after=6, indent=1)
    for n, sz, bf, af in (("Heading 1", 16, 0, 18), ("Heading 2", 14, 14, 6), ("Heading 3", 13, 10, 4)):
        font(S[n], sz, bold=True, italic=(n == "Heading 3"), color="1F3864" if n != "Heading 3" else "000000")
        para(S[n], before=bf, after=af, line=1.2, align=AL.CENTER if n == "Heading 1" else AL.LEFT, keep=True)
    S["Heading 1"].paragraph_format.page_break_before = True
    for n in ("Image Caption", "Table Caption"):
        font(S[n], 12, italic=False); para(S[n], before=4 if n[0] == "I" else 8, after=12 if n[0] == "I" else 5, line=1.1, align=AL.CENTER, keep=n[0] == "T")
    if "Captioned Figure" in [x.name for x in S]:
        font(S["Captioned Figure"], 13); para(S["Captioned Figure"], before=8, after=2, line=1.0, align=AL.CENTER, keep=True)
    font(S["Source Code"], 9.5, name="Consolas"); para(S["Source Code"], before=0, after=8, line=1.1, align=AL.LEFT)
    for n in ("Verbatim Char",):
        font(S[n], 9.5, name="Consolas")


def code_boxes(d):
    for p in d.paragraphs:
        if p.style.name == "Source Code":
            pr = p._p.get_or_add_pPr(); b = OxmlElement("w:pBdr")
            for e in ("top", "left", "bottom", "right"):
                x = OxmlElement(f"w:{e}")
                for k, v in (("val", "single"), ("sz", "4"), ("space", "5"), ("color", "B7BDC9")): x.set(qn(f"w:{k}"), v)
                b.append(x)
            pr.append(b)
            s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:fill"), "F7F8FB"); pr.append(s)
            p.paragraph_format.keep_together = True
            p.paragraph_format.left_indent = Cm(.25); p.paragraph_format.right_indent = Cm(.25)


def cover(d, anchor, sub):
    """Bìa và phụ bìa, đặt trước ``anchor``."""
    def add(t, size=13, bold=True, after=0, before=0, al=AL.CENTER, italic=False):
        p = anchor.insert_paragraph_before(); r = p.add_run(t); r.bold, r.italic, r.font.size = bold, italic, Pt(size)
        f = p.paragraph_format; f.alignment, f.space_before, f.space_after, f.first_line_indent, f.line_spacing = al, Pt(before), Pt(after), Cm(0), 1.2
        return p
    add("ĐẠI HỌC QUỐC GIA HÀ NỘI", 14); add("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ", 14, after=18)
    p = anchor.insert_paragraph_before(); p.alignment = AL.CENTER; p.paragraph_format.first_line_indent = Cm(0)
    p.add_run().add_picture(str(ROOT / "figures/uet_logo.png"), width=Cm(3.2))
    add("Nguyễn Văn Biển", 14, before=22, after=38)
    add(TITLE, 18, after=46)
    add("DỰ ÁN KHOA HỌC", 15, after=8); add("Ngành: Khoa học máy tính", 14, after=44 if sub else 190)
    if sub:
        add("Cán bộ hướng dẫn: TS. Vũ Thị Hồng Nhạn", 14, al=AL.LEFT, after=8)
        add("Sinh viên: Nguyễn Văn Biển - MSSV 23021477", 14, al=AL.LEFT, after=8)
        add("Lớp: QH-2023-I/CQ-I-CS3", 14, al=AL.LEFT, after=72)
    last = add("HÀ NỘI - 2026", 14)
    from docx.enum.text import WD_BREAK
    last.add_run().add_break(WD_BREAK.PAGE)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tk = tokens()
    def fill(t):
        t = re.sub(r"\{\{(\w+)\}\}", lambda m: tk[m[1]], t)
        return t
    front = fill((ROOT / "00_dau.md").read_text(encoding="utf-8"))
    body = fill("\n\n".join((ROOT / f).read_text(encoding="utf-8") for f in ("01_mo_dau_tong_quan.md", "02_thiet_ke.md", "03_thuc_nghiem_ket_luan.md")))
    body = body.replace("(figures/", "(figures_bc/")
    body, refs = number(body)
    ab = "# Bảng các ký hiệu, chữ viết tắt\n\n| Ký hiệu | Ý nghĩa |\n|:--|:--------|\n" + "\n".join(f"| {a} | {b} |" for a, b in ABBR)
    md = front + "\n\n# MUCLUC\n\n" + ab + "\n\n# DSHINH\n\n" + body + "\n\n" + refs
    dst = OUT / f"{NAME}.docx"
    pandoc(md, dst)
    d = Document(dst)
    for tg in ("w:bookmarkStart", "w:bookmarkEnd"):          # bỏ dấu trang của pandoc, mục lục Word tự tạo
        for e in list(d.element.body.iter(qn(tg))): e.getparent().remove(e)
    new_styles(d)
    style_tables(d); equations(d); code_boxes(d)
    ps = d.paragraphs
    # Bìa
    h = [p for p in ps if p.style.name == "Heading 1"]
    cover(d, h[0], False); cover(d, h[0], True)
    for p in h:
        t = p.text
        if t in ("Tóm tắt", "Abstract"):
            p.style = d.styles["DauTrang"]
            p.paragraph_format.page_break_before = t == "Abstract"
            en = t == "Abstract"
            p.text = ("A STUDY ON CONTINUAL LEARNING OF PER-RESIDENT HABITS IN MULTI-RESIDENT SMART HOMES" if en else TITLE)
            nx = p._p.getnext()
            for s, it, b in (("Nguyen Van Bien" if en else "Nguyễn Văn Biển", False, True),
                             ("QH-2023-I/CQ, Computer Science" if en else "Khóa QH-2023-I/CQ, ngành Khoa học máy tính", True, False)):
                q = copy.deepcopy(p._p); nx.addprevious(q)
                from docx.text.paragraph import Paragraph
                q = Paragraph(q, p._parent); q.text = s; q.paragraph_format.page_break_before = False
                q.runs[0].bold, q.runs[0].italic, q.runs[0].font.size = b, it, Pt(12)
            p.runs[0].font.size = Pt(13)
            e = nx
            while e is not None and e.tag == qn("w:p"):
                q = Paragraph(e, p._parent)
                if q.style.name.startswith(("Heading", "DauTrang")): break
                q.style = d.styles["TomTat"]; e = e.getnext()
        elif t in ("Lời cam đoan", "Bảng các ký hiệu, chữ viết tắt"):
            p.style = d.styles["DauTrang"]; p.paragraph_format.page_break_before = True
        elif t in ("MUCLUC", "DSHINH"):
            p.style = d.styles["DauTrang"]; p.paragraph_format.page_break_before = True
            anchor = Paragraph(p._p.getnext(), p._parent)
            if t == "MUCLUC":
                p.text = "Mục lục"; field(anchor.insert_paragraph_before(), 'TOC \\o "1-2" \\h \\z')
            else:
                p.text = "Danh mục hình vẽ"
                field(anchor.insert_paragraph_before(), 'TOC \\h \\z \\t "Image Caption,1"')
                q = anchor.insert_paragraph_before("Danh mục bảng"); q.style = d.styles["DauTrang"]; q.paragraph_format.space_before = Pt(16)
                field(anchor.insert_paragraph_before(), 'TOC \\h \\z \\t "Table Caption,1"')
                # Ngắt phần: đánh số trang từ chương Mở đầu
                sp = anchor.insert_paragraph_before(); body_start = anchor
                sec = copy.deepcopy(d.element.body.sectPr); ty = OxmlElement("w:type"); ty.set(qn("w:val"), "nextPage"); sec.insert(0, ty)
                sp._p.get_or_add_pPr().append(sec)
                body_start.paragraph_format.page_break_before = False
    for tb in d.tables:                                    # khoảng cách giữa bảng và đoạn văn sau nó
        e = tb._tbl.getnext()
        if e is not None and e.tag == qn("w:p"):
            q = Paragraph(e, d._body)
            if not q.style.name.startswith(("Heading", "DauTrang")): q.paragraph_format.space_before = Pt(9)
    for sct in d.sections:
        sct.page_width, sct.page_height = Cm(21), Cm(29.7)
        sct.top_margin, sct.bottom_margin, sct.left_margin, sct.right_margin = Cm(2.5), Cm(3), Cm(3), Cm(2)
        sct.footer_distance = Cm(1.5)
    last = d.sections[-1]
    last.footer.is_linked_to_previous = False
    pg = OxmlElement("w:pgNumType"); pg.set(qn("w:start"), "1"); last._sectPr.append(pg)
    fp = last.footer.paragraphs[0]; fp.alignment = AL.CENTER; fp.paragraph_format.first_line_indent = Cm(0); field(fp, "PAGE")
    cp = d.core_properties; cp.title = TITLE.capitalize(); cp.author = "Nguyễn Văn Biển"; cp.comments = ""; cp.language = "vi-VN"
    d.save(dst)
    ps1 = OUT / "_w.ps1"
    ps1.write_text(f"""$ErrorActionPreference='Stop'
$w = New-Object -ComObject Word.Application; $w.Visible=$false; $w.DisplayAlerts=0
try {{
 $d = $w.Documents.Open('{dst.resolve()}')
 foreach ($n in -20,-21,-22) {{ $s=$d.Styles.Item($n); $s.Font.Name='Times New Roman'; $s.Font.Size=12; $s.ParagraphFormat.FirstLineIndent=0; $s.ParagraphFormat.SpaceAfter=3; $s.ParagraphFormat.LineSpacingRule=0; $s.ParagraphFormat.Alignment=0; $s.ParagraphFormat.TabStops.ClearAll(); [void]$s.ParagraphFormat.TabStops.Add(453,2,1) }}
 $d.Styles.Item(-20).Font.Bold=0
 foreach ($t in $d.TablesOfContents) {{ $t.Update() }}
 [void]$d.Fields.Update()
 foreach ($t in $d.TablesOfContents) {{ $t.UpdatePageNumbers() }}
 $d.Save()
 $d.ExportAsFixedFormat('{(OUT / (NAME + ".pdf")).resolve()}',17,$false,0,0,1,1,0,$true,$true,1)
 "pages: " + $d.ComputeStatistics(2)
 $d.Close($false)
}} finally {{ $w.Quit() }}
""", encoding="utf-8-sig")
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)], capture_output=True, text=True)
    print(r.stdout, r.stderr[-1500:]); ps1.unlink()


if __name__ == "__main__":
    main()
