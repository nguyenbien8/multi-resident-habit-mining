"""Xuất báo cáo sang LaTeX cho Overleaf, từ cùng nguồn markdown với bản PDF.

Chạy: PYTHONPATH=src python du_an/build_latex.py <thư mục xuất>
"""
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_report import ABBR
from numbers_v2 import tokens
from refs import REFS

ROOT = Path(__file__).resolve().parent
OUT = Path(sys.argv[1])
PRE = r"""% =====================================================================
%  DỰ ÁN KHOA HỌC - Trường Đại học Công nghệ, ĐHQGHN
%  Khung trình bày theo các khóa luận mẫu của Khoa CNTT
%  Overleaf: Menu > Compiler = pdfLaTeX, Main document = main.tex
% =====================================================================
\documentclass[12pt,a4paper,oneside]{report}
\usepackage[fontsize=13pt]{fontsize}

% ---------- Tiếng Việt ----------
\usepackage[utf8]{inputenc}
\usepackage[T5]{fontenc}
\usepackage[english,vietnamese]{babel}
\usepackage{lmodern}

% ---------- Trang, khoảng cách ----------
\usepackage[left=3cm,right=2cm,top=2.5cm,bottom=3cm]{geometry}
\usepackage{setspace}
\setstretch{1.3}
\setlength{\parindent}{1cm}
\setlength{\parskip}{5pt}
\usepackage{indentfirst}
\raggedbottom
\emergencystretch=2em

% ---------- Toán, bảng, hình ----------
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{calc}
\usepackage{array,booktabs,longtable,multirow,tabularx}
\usepackage{float}
\floatplacement{figure}{!htbp}
\floatplacement{table}{!htbp}
\renewcommand{\topfraction}{0.85}
\renewcommand{\bottomfraction}{0.7}
\renewcommand{\textfraction}{0.1}
\setcounter{topnumber}{3}
\setcounter{totalnumber}{5}
\renewcommand{\floatpagefraction}{0.75}
\usepackage{needspace}
\usepackage[font=small,labelsep=colon,justification=centering]{caption}
\captionsetup[table]{skip=5pt}
\captionsetup[figure]{skip=6pt}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{calc}
\usepackage{etoolbox}
\AtBeginEnvironment{table}{\small\setstretch{1.08}\setlength{\parskip}{0pt}\setlength{\tabcolsep}{5pt}}
\renewcommand{\arraystretch}{1.25}
\usepackage[ruled,vlined,linesnumbered]{algorithm2e}
\SetAlgorithmName{Thuật toán}{thuật toán}{Danh sách thuật toán}
\SetKwInput{KwIn}{Đầu vào}
\SetKwInput{KwOut}{Đầu ra}
\usepackage{enumitem}
\setlist{itemsep=2pt,topsep=3pt,parsep=2pt}
\providecommand{\tightlist}{}
\usepackage{fancyvrb}
\usepackage{newunicodechar}
\newunicodechar{ė}{\.{e}}
\newunicodechar{Ž}{\v{Z}}
\newunicodechar{ž}{\v{z}}
%%UNI%%

% ---------- Chương, mục (theo khóa luận mẫu) ----------
\usepackage{titlesec}
\titleformat{\chapter}[display]{\normalfont\bfseries\raggedright}{\fontsize{26.9pt}{32pt}\selectfont\chaptertitlename\ \thechapter}{1pt}{\fontsize{22.4pt}{27pt}\selectfont}
\titlespacing*{\chapter}{0pt}{-5pt}{6pt}
\titleformat{name=\chapter,numberless}[block]{\normalfont\bfseries\fontsize{26.9pt}{32pt}\selectfont\raggedright}{}{0pt}{}
\titlespacing*{name=\chapter,numberless}{0pt}{0pt}{16pt}
\titleformat{\section}{\normalfont\fontsize{14.9pt}{18pt}\selectfont\bfseries}{\thesection}{1em}{}
\titlespacing*{\section}{0pt}{14pt}{7pt}
\titleformat{\subsection}{\normalfont\normalsize\bfseries}{\thesubsection}{1em}{}
\titlespacing*{\subsection}{0pt}{10pt}{7pt}
% Tiêu đề nhỏ căn giữa cho lời cảm ơn, cam đoan, tóm tắt, abstract
\newcommand{\dautrang}[1]{\muc{#1}{\centering\normalfont\fontsize{14.9pt}{18pt}\selectfont\bfseries #1\par}\vspace{8pt}}
\setcounter{secnumdepth}{2}
\setcounter{tocdepth}{2}
\usepackage[titles]{tocloft}
\renewcommand{\cftchappresnum}{Chương\ }
\setlength{\cftchapnumwidth}{5.6em}
\providecommand{\muc}[1]{\clearpage\phantomsection\addcontentsline{toc}{chapter}{#1}}
\newcommand{\chuky}{\par\vspace{0.8cm}\begin{flushright}\begin{tabular}{c}Hà Nội, ngày \ldots\ tháng \ldots\ năm 2026\\ \textbf{Sinh viên}\\[2.2cm] Nguyễn Văn Biển\end{tabular}\end{flushright}}

\usepackage{xurl}
\usepackage[hidelinks,unicode]{hyperref}
\usepackage{bookmark}

\begin{document}
% ---------------- Bìa ----------------
\pagenumbering{gobble}
\input{phan_dau/bia}

% ---------------- Phần đầu ----------------
\pagenumbering{roman}
\input{phan_dau/cam_on}
\input{phan_dau/cam_doan}
\input{phan_dau/tom_tat}
\input{phan_dau/abstract}
\renewcommand{\contentsname}{Mục lục}
\renewcommand{\listfigurename}{Danh sách hình vẽ}
\renewcommand{\listtablename}{Danh sách bảng}
\muc{Mục lục}
\tableofcontents
\muc{Danh sách hình vẽ}
\listoffigures
\muc{Danh sách bảng}
\listoftables
\muc{Danh mục các từ viết tắt}
\input{phan_dau/viet_tat}

% ---------------- Nội dung ----------------
\clearpage
\pagenumbering{arabic}
\input{chuong/chuong1}
\input{chuong/chuong2}
\input{chuong/chuong3}
\input{chuong/chuong4}
\input{chuong/chuong5}
\input{chuong/phu_luc}
\input{tai_lieu}
\end{document}
"""
COVER = r"""% Bìa chính, phụ bìa, bìa tiếng Anh: khung viền kép như khóa luận mẫu
% \trangbia{trường}{tên sinh viên}{tên đề tài}{loại và ngành}{người hướng dẫn}{nơi, năm}
\newcommand{\trangbia}[6]{%
\begin{titlepage}\centering\setlength{\parindent}{0pt}\setlength{\parskip}{0pt}%
\begin{tikzpicture}[remember picture,overlay]
\draw[line width=3bp] ($(current page.north west)+(2.5cm,-2.5cm)$) rectangle ($(current page.south east)+(-1.5cm,2.5cm)$);
\draw[line width=1bp] ($(current page.north west)+(2.65cm,-2.65cm)$) rectangle ($(current page.south east)+(-1.65cm,2.65cm)$);
\end{tikzpicture}\par
\vspace*{0.3cm}
{\bfseries #1\par}
\vspace{0.4cm}\includegraphics[width=4.6cm]{figures/uet_logo.png}\par\vspace{0.5cm}
{\bfseries #2\par}\vspace{1.7cm}
{\fontsize{15.5pt}{18.6pt}\selectfont\bfseries #3\par}
\vspace{1.9cm}{\bfseries #4\par}
\vspace{1.6cm}{\raggedright\leftskip=1.2cm\bfseries #5\par}
\vfill{\bfseries #6\par}\vspace*{0.9cm}
\end{titlepage}}
\newcommand{\tendetai}{NGHIÊN CỨU PHƯƠNG PHÁP HỌC LIÊN TỤC\\ THÓI QUEN SINH HOẠT CỦA TỪNG CƯ DÂN\\ TRONG NHÀ THÔNG MINH NHIỀU NGƯỜI}
\trangbia{ĐẠI HỌC QUỐC GIA HÀ NỘI\\ TRƯỜNG ĐẠI HỌC CÔNG NGHỆ}{Nguyễn Văn Biển}{\tendetai}{DỰ ÁN KHOA HỌC\\ Ngành: Khoa học máy tính}{}{HÀ NỘI - 2026}
\trangbia{ĐẠI HỌC QUỐC GIA HÀ NỘI\\ TRƯỜNG ĐẠI HỌC CÔNG NGHỆ}{Nguyễn Văn Biển}{\tendetai}{DỰ ÁN KHOA HỌC\\ Ngành: Khoa học máy tính}{Mã sinh viên: 23021477\\ Lớp: QH-2023-I/CQ-I-CS3\\ Cán bộ hướng dẫn: TS. Vũ Thị Hồng Nhạn}{HÀ NỘI - 2026}
\trangbia{VIETNAM NATIONAL UNIVERSITY, HANOI\\ UNIVERSITY OF ENGINEERING AND TECHNOLOGY}{Nguyen Van Bien}{A STUDY ON CONTINUAL LEARNING\\ OF PER-RESIDENT HABITS\\ IN MULTI-RESIDENT SMART HOMES}{RESEARCH PROJECT\\ Major: Computer Science}{Supervisor: Dr. Vu Thi Hong Nhan}{HANOI - 2026}
"""
CAM_ON = r"""\dautrang{Lời cảm ơn}
Trước hết, tôi xin bày tỏ lòng biết ơn tới TS. Vũ Thị Hồng Nhạn, người đã định hướng, góp ý và đồng hành cùng tôi từ đợt thực tập đến khi thực hiện dự án này.

Tôi xin cảm ơn các thầy cô Trường Đại học Công nghệ, Đại học Quốc gia Hà Nội đã trang bị cho tôi nền tảng kiến thức trong những năm học tập.

Tôi cũng xin cảm ơn nhóm CASAS, Đại học Bang Washington, đã công bố công khai các bộ dữ liệu nhà thông minh được sử dụng trong dự án.

Cuối cùng, tôi xin cảm ơn gia đình và bạn bè đã luôn động viên, ủng hộ tôi.

Do thời gian và kiến thức còn hạn chế, dự án khó tránh khỏi thiếu sót. Tôi rất mong nhận được góp ý của thầy cô để hoàn thiện hơn.
\chuky
"""
ALG = {1: r"""\begin{algorithm}[!htbp]
\small\setstretch{1.15}
\caption{Học tiếp một tuần ở tầng nhận dạng}\label{alg:week}
\KwIn{dữ liệu tuần mới $(X,Y)$; tập chuyên gia $E$; bộ đệm $D$; ngưỡng $\theta$}
\KwOut{$E$, $D$, $\theta$ đã cập nhật; dữ liệu thô của tuần được bỏ đi}
\ForEach(\tcp*[f]{đo trước khi học}){chuyên gia $b \in E$}{
  cập nhật điểm $q_{bk}$ với mọi hoạt động $k$ có trong $Y$\;
}
cập nhật ngưỡng $\theta_k$ với mọi hoạt động $k$ có trong $Y$\;
huấn luyện chuyên gia mới trên $(X,Y)\cup D$\;
đặt điểm khởi tạo của chuyên gia mới bằng điểm cao nhất hiện có theo từng hoạt động\;
thêm chuyên gia mới vào $E$\;
\If{$|E| > M$}{
  bỏ chuyên gia có (điểm trung bình $\times$ hệ số suy giảm) nhỏ nhất\;
}
$D \leftarrow$ mẫu chọn cân bằng theo hoạt động từ $(X,Y)\cup D$\;
\end{algorithm}""", 2: r"""\begin{algorithm}[!htbp]
\small\setstretch{1.15}
\caption{Học tiếp một ngày ở bộ nhớ thói quen}\label{alg:day}
\KwIn{tập nút $N_{ra}$; các lần thực hiện $G_{ra}$ của ngày $d$}
\KwOut{$H_d=\{(r,a,c)$: nút ở trạng thái hoạt động$\}$}
\ForEach{cặp $(r,a)$ có trong $N$ hoặc $G$}{
  ghép một-một nút với lần thực hiện sao cho $|\delta|\le 30$ phút \tcp*{Hungary}
  \ForEach{nút trong $N_{ra}$}{
    cập nhật tuổi và hai độ mạnh; nếu được ghép thì cập nhật $c$\;
  }
  tạo nút ứng viên cho lần thực hiện không được ghép và cách mọi nút quá 30 phút\;
  gộp các nút cách nhau dưới 30 phút\;
  chuyển trạng thái: ứng viên, hoạt động, ngủ hoặc xóa\;
}
\end{algorithm}"""}
UNI = {"θ": r"\theta", "δ": r"\delta", "∪": r"\cup", "≤": r"\le", "≥": r"\ge", "→": r"\rightarrow", "←": r"\leftarrow", "×": r"\times", "±": r"\pm", "φ": r"\varphi", "τ": r"\tau", "−": "-", "≈": r"\approx", "∈": r"\in"}


def quotes(md):
    """Ngoặc kép thẳng thành ngoặc kép cong, trừ trong mã nguồn."""
    s = re.split(r"(```.*?```|`[^`\n]*`)", md, flags=re.S)
    keep, t = s[1::2], "\x00".join(s[::2])
    t = re.sub(r'"([^"\n]*)"', "“\\1”", t)
    for k in keep: t = t.replace("\x00", k, 1)
    return t


def float_tables(r):
    """Đổi longtable của pandoc thành bảng trôi (table + tabular) để trang không bị trống."""
    def f(m):
        t = re.sub(r"(\\begin\{minipage\}\[b\]\{\\linewidth\}\\(?:raggedright|centering))", r"\1\\bfseries", m[1])
        spec, rest = re.match(r"\[\]\{(@\{\}.*?@\{\})\}\s*(.*)", t, flags=re.S).groups()
        cap, rest = rest.split("\\tabularnewline", 1)
        head = rest.split("\\endfirsthead")[0].strip()
        foot, body = rest.split("\\endhead", 1)[1].split("\\endlastfoot", 1)
        return f"\\begin{{table}}[!htbp]\n\\centering\n{cap.strip()}\n\\begin{{tabular}}{{{spec}}}\n{head}\n{body.strip()}\n{foot.strip()}\n\\end{{tabular}}\n\\end{{table}}"
    return re.sub(r"\\begin\{longtable\}(.*?)\\end\{longtable\}", f, r, flags=re.S)


def tex(md):
    md = quotes(md)
    r = subprocess.run(["pandoc", "-f", "markdown-smart", "-t", "latex", "--columns=30", "--top-level-division=chapter"], input=md, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    r = re.sub(r"\\begin\{verbatim\}(.*?)\\end\{verbatim\}", lambda m: "\\begin{Verbatim}[frame=single,framesep=6pt,fontsize=\\scriptsize,rulecolor=\\color{gray}]" + m[1] + "\\end{Verbatim}", r, flags=re.S)
    r = r.replace("\\pandocbounded", "")
    r = re.sub(r"\\includegraphics\[[^\]]*?width=([\d.]+cm)[^\]]*\]", r"\\includegraphics[width=\1]", r)
    r = r.replace("\\begin{Verbatim}", "\\needspace{8\\baselineskip}\n\\begin{Verbatim}")
    r = float_tables(short_captions(r))
    r = re.sub(r"\\hypertarget\{[^}]*\}\{%\n(.*?)\}\n", r"\1\n", r)
    return r


def short_captions(r):
    """Danh sách hình, bảng chỉ lấy câu đầu của chú thích."""
    def f(m):
        c = re.sub(r"\s+", " ", m[1]); k = re.split(r"\. |; | \(|: ", c)[0]
        return f"\\caption[{{{k}}}]{{{c}}}" if k != c and k.count("{") == k.count("}") and k.count("$") % 2 == 0 else f"\\caption{{{c}}}"
    return re.sub(r"\\caption\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}", f, r)


def prep(t):
    """Đưa hình, bảng, công thức, trích dẫn về lệnh LaTeX trước khi qua pandoc."""
    t = re.sub(r"```\nThuật toán (\d)\..*?\n```", lambda m: "```{=latex}\n" + ALG[int(m[1])] + "\n```", t, flags=re.S)
    t = re.sub(r"^\$\$ (W_k\^t=.*?),\\qquad (H\^t.*?) \$\$", lambda m: "$$ \\begin{gathered}" + m[1] + ",\\\\ " + m[2] + "\\end{gathered} $$", t, flags=re.M)
    t = re.sub(r"^\$\$(.*?)\$\$ \{#eq:(\w+)\}", lambda m: f"```{{=latex}}\n\\begin{{equation}}\n{m[1].strip()}\n\\label{{eq:{m[2]}}}\n\\end{{equation}}\n```", t, flags=re.M | re.S)
    t = re.sub(r"^Table: (.*) \{#tbl:(\w+)\}", r"Table: \1 `\\label{tbl:\2}`{=latex}", t, flags=re.M)
    nm = {"fig": "Hình~\\ref{fig:%s}", "tbl": "Bảng~\\ref{tbl:%s}", "eq": "\\eqref{eq:%s}"}
    t = re.sub(r"\[\[(fig|tbl|eq):(\w+)\]\]", lambda m: f"`{nm[m[1]] % m[2]}`{{=latex}}", t)
    return re.sub(r"\[((?:@\w+(?:;\s*)?)+)\]", lambda m: "`\\cite{" + ",".join(re.findall(r"@(\w+)", m[1])) + "}`{=latex}", t)


def main():
    if OUT.exists(): shutil.rmtree(OUT)
    for d in ("phan_dau", "chuong", "figures"): (OUT / d).mkdir(parents=True)
    tk = tokens(); tk["T_REAL"] = tk["T_REAL"].replace(" / ", "/"); fill = lambda t: re.sub(r"\{\{(\w+)\}\}", lambda m: tk[m[1]], t)
    w = lambda f, s: (OUT / f).write_text(s, encoding="utf-8")
    body = prep(fill("\n\n".join((ROOT / f).read_text(encoding="utf-8") for f in ("01_mo_dau_tong_quan.md", "02_thiet_ke.md", "03_thuc_nghiem_ket_luan.md"))))
    parts = []; code = False
    for ln in body.split("\n"):
        if ln.startswith("```"): code = not code
        if ln.startswith("# ") and not code: parts.append([])
        parts[-1].append(ln)
    parts = ["\n".join(p) for p in parts]; assert len(parts) == 7, len(parts)
    for i in range(5): w(f"chuong/chuong{i + 1}.tex", tex(parts[i]))
    ap = ["\\appendix\n\\renewcommand{\\chaptertitlename}{Phụ lục}\n\\addtocontents{toc}{\\protect\\renewcommand{\\protect\\cftchappresnum}{Phụ lục\\ }}\n"]
    for p in parts[5:]:
        p = re.sub(r"^# Phụ lục \w\. (.*?) \{\.unnumbered\}", r"# \1", p); ap.append(tex(p))
    w("chuong/phu_luc.tex", "\n".join(ap))
    used = set(re.findall(r"\w+", " ".join(re.findall(r"\\cite\{([^}]*)\}", body))))
    ks = sorted(used, key=lambda k: REFS[k][0].lower().replace("ž", "z"))
    w("tai_lieu.tex", "\\renewcommand{\\bibname}{Tài liệu tham khảo}\n\\muc{Tài liệu tham khảo}\n\\begin{thebibliography}{99}\n"
      + "\n".join(f"\\bibitem{{{k}}} {tex(REFS[k][1]).strip()}" for k in ks) + "\n\\end{thebibliography}\n")
    fr = fill((ROOT / "00_dau.md").read_text(encoding="utf-8")); sec = re.split(r"^# .*$", fr, flags=re.M)[1:]
    w("phan_dau/tom_tat.tex", "\\dautrang{Tóm tắt}\n{\\small\n" + tex(sec[0].replace("**Tóm tắt:** ", "")) + "\\par}\n")
    w("phan_dau/abstract.tex", "\\dautrang{Abstract}\n\\begin{otherlanguage}{english}\\small\n" + tex(sec[1].replace("**Abstract:** ", "")) + "\\par\\end{otherlanguage}\n")
    w("phan_dau/cam_on.tex", CAM_ON)
    w("phan_dau/cam_doan.tex", "\\dautrang{Lời cam đoan}\n" + tex(sec[2].split(":::")[0]) + "\\chuky\n")
    w("phan_dau/viet_tat.tex", "\\chapter*{Danh mục các từ viết tắt}\n{\\small\\setstretch{1.15}\\renewcommand{\\arraystretch}{1.35}\n\\noindent\\begin{tabularx}{\\textwidth}{|>{\\bfseries}p{2.3cm}|>{\\raggedright\\arraybackslash}X|}\n\\hline\nTừ viết tắt & \\textbf{Ý nghĩa}\\\\\\hline\n" + "\n".join(f"{a} & {b}\\\\\\hline" for a, b in ABBR) + "\n\\end{tabularx}\\par}\n")
    w("phan_dau/bia.tex", COVER)
    alltex = "".join(p.read_text(encoding="utf-8") for p in OUT.rglob("*.tex"))
    for f in {"figures/uet_logo.png", *re.findall(r"figures/\w+\.png", alltex)}: shutil.copy(next(q for q in (ROOT / f.replace("figures/", "figures_bc/"), ROOT / f) if q.exists()), OUT / f)
    w("main.tex", PRE.replace("%%UNI%%", "\n".join(f"\\newunicodechar{{{a}}}{{\\ensuremath{{{b}}}}}" for a, b in UNI.items())))
    # Kiểm tra tĩnh: ký tự lạ, nhãn, ngoặc
    vi = set("ăâđêôơưĂÂĐÊÔƠƯáàảãạắằẳẵặấầẩẫậéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ"); vi |= {c.upper() for c in vi} | set("–—“”‘’…öžáùÉéëėŽ")
    bad = {c for c in alltex if ord(c) > 126} - vi - set(UNI); print("ký tự cần xem:", bad)
    lab = re.findall(r"\\label\{([^}]*)\}", alltex); ref = set(re.findall(r"\\(?:eq)?ref\{([^}]*)\}", alltex))
    print("nhãn trùng:", {x for x in lab if lab.count(x) > 1}, "tham chiếu thiếu:", ref - set(lab))
    for p in OUT.rglob("*.tex"):
        s = re.sub(r"\\begin\{Verbatim\}.*?\\end\{Verbatim\}", "", p.read_text(encoding="utf-8"), flags=re.S); s = re.sub(r"\\[{}]", "", s)
        if s.count("{") != s.count("}"): print("LỆCH NGOẶC", p, s.count("{"), s.count("}"))
        b, e = re.findall(r"\\begin\{(\w+\*?)\}", s), re.findall(r"\\end\{(\w+\*?)\}", s)
        if p.name != "main.tex" and sorted(b) != sorted(e): print("LỆCH MÔI TRƯỜNG", p)
    z = OUT.parent / "bao_cao_v2_overleaf.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for p in sorted(OUT.rglob("*")):
            if p.is_file(): f.write(p, p.relative_to(OUT).as_posix())
    print(z, round(z.stat().st_size / 1e6, 2), "MB")


if __name__ == "__main__":
    main()
