"""Nội dung slide. Chạy: PYTHONPATH=src python du_an/build_slides.py <thư mục xuất>

Bộ vẽ mặc định là HTML (slide_html.py); slide_pptx.py có cùng giao diện, dùng khi cần bản PowerPoint.
"""
import json
import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from numbers_v2 import HM, R as RES, n
from slide_html import *


def md(key):
    return [[c.strip() for c in r.strip("|").split("|")] for r in T[key].split("\n") if not re.match(r"\|:?-", r)]


SEC = {1: ("01", "Giới thiệu"), 2: ("02", "Tổng quan"), 3: ("03", "Phương pháp PHCL"), 4: ("04", "Thực nghiệm"), 5: ("05", "Kết luận")}


def slide(k, sub, notes): return S(*SEC[k], sub, notes)


# ------------------------------------------------------------------ 1. Bìa
s = S(notes="""Em chào cô và các thầy cô. Em là Nguyễn Văn Biển. Hôm nay em trình bày dự án: Nghiên cứu phương pháp học liên tục thói quen sinh hoạt của từng cư dân trong nhà thông minh nhiều người, do cô Vũ Thị Hồng Nhạn hướng dẫn.""", layout="TITLE")
s.logos_title()
s.rect(581, 0, 139, 68, "FFFFFF", line=None)
s.text("TRƯỜNG ĐẠI HỌC CÔNG NGHỆ - ĐẠI HỌC QUỐC GIA HÀ NỘI", 172, 41, 375, 18, 10, bold=True); s.text("KHOA CÔNG NGHỆ THÔNG TIN", 172, 58, 375, 18, 10, color=GREEN2, bold=True)
s.text("Nghiên cứu phương pháp học liên tục\nthói quen sinh hoạt của từng cư dân\ntrong nhà thông minh nhiều người", 45, 98, 630, 92, 20, color="434343")
s.rect(206, 196, 308, 2, NAVY, line=None)
s.text("DỰ ÁN KHOA HỌC\nNĂM HỌC 2026-2027", 172, 206, 375, 44, 14, bold=True)
s.text("**Người thực hiện:**   Nguyễn Văn Biển  -  23021477\n**Người hướng dẫn:**   TS. Vũ Thị Hồng Nhạn", 140, 286, 440, 56, 12.5, gap=8)

# ------------------------------------------------------------------ 2. Nội dung
s = S(notes="""Bài trình bày gồm năm phần. Trọng tâm là phần 3, thiết kế kiến trúc PHCL: mỗi tầng nhận gì, làm gì, và vì sao thiết kế như vậy. Phần thực nghiệm dùng để minh họa và kiểm chứng thiết kế đó.""", layout="BLANK")
s.text("Nội dung", 25, 42, 671, 56, 30, bold=True)
for i, t in enumerate(("GIỚI THIỆU", "TỔNG QUAN", "PHƯƠNG PHÁP\nPHCL", "THỰC NGHIỆM", "KẾT LUẬN")):
    x = 47 + 129.6 * i; s.rect(x, 149, 117, 157, NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, line=None, r=.07)
    s.text(f"0{i + 1}", x + 4, 155, 45, 28, 18, color="FFFFFF", bold=True, align=PP_ALIGN.LEFT); s.text(t, x + 3, 205, 111, 46, 11.5, color="FFFFFF", bold=True)

# ------------------------------------------------------------------ 3–9. Giới thiệu
s = S(*SEC[1], None, """Bài toán như sau. Nhà có hai người ở, trên tường gắn các cảm biến chuyển động. Cảm biến chỉ biết có người đi qua, không biết là ai, nên mọi sự kiện trộn vào một luồng. Từ luồng đó, hệ thống cần cho biết thói quen của từng người: R1 thường dậy mấy giờ, R2 thường uống thuốc mấy giờ. Và vì cuộc sống thay đổi, hệ thống phải học tiếp mỗi ngày, không phải học một lần rồi thôi.""")
s.text("Nghiên cứu phương pháp {b|học liên tục}\n{g|thói quen của từng cư dân} trong {o|nhà thông minh nhiều người}", 60, 66, 600, 50, 16, bold=True)
s.pic(ROOT / "figures/problem.png", 30, 130, box=(660, 220), alt="Dòng cảm biến trộn lẫn của hai người được tách thành thói quen của từng người")

s = slide(1, "Khó khăn và thử thách: nhiều người, một luồng dữ liệu", """Khó khăn thứ nhất là nhà có nhiều người. Đây là giờ bắt đầu các hoạt động ở nhà Cairo, một nhà thật trong bộ CASAS. Buổi sáng, R1 dậy, R2 dậy, R2 uống thuốc và ăn sáng đều rơi vào khoảng 6 đến 9 giờ rưỡi. Uống thuốc và ăn sáng còn dùng chung cảm biến bếp. Nếu chỉ nhìn giờ và vị trí thì không tách được ai làm gì.""")
s.bullets(["Cảm biến chuyển động chỉ biết **có người đi qua**, không biết **là ai**.", "Buổi sáng ở nhà Cairo: R1 dậy, R2 dậy, R2 uống thuốc, ăn sáng **chồng lên nhau** từ 6:00 đến 9:30.", "Uống thuốc và ăn sáng dùng **chung cảm biến bếp**."], 14, 92, 268, 230)
s.pic(ROOT / "figures/hours.png", 290, 78, box=(415, 278), alt="Giờ bắt đầu hoạt động ở nhà Cairo")
s.text("Giờ bắt đầu của từng hoạt động ở nhà Cairo", 290, 358, 415, 18, 10.5, bold=True)

s = slide(1, "Khó khăn và thử thách: thói quen thay đổi", """Khó khăn thứ hai là thói quen thay đổi. Một người có thể đổi giờ thuốc, thêm việc mới, hoặc đi vắng rồi quay lại. Nếu học một lần thì mô hình sai dần. Nếu học lại từ đầu mỗi lần thì tốn kém và phải lưu dữ liệu riêng tư mãi. Vậy phải học tiếp. Nhưng học tiếp lại vướng mâu thuẫn kinh điển của Grossberg: muốn giữ cái cũ thì chậm nhận cái mới, muốn nhận cái mới nhanh thì dễ quên cái cũ.""")
s.bullets(["Vấn đề **tính ổn định** và **tính mềm dẻo** (the stability-plasticity dilemma) [Gros1988]:", "  Ổn định: giữ được **điều đã học**. R1 đi vắng hai tuần thì không quên hẳn thói quen của R1.", "  Mềm dẻo: nhận nhanh **điều mới**. R2 đổi giờ thuốc thì biết sau vài ngày."], 14, 76, 690, 96)
for x, t, c, f in ((40, "Học một lần", "Sai dần khi nếp sống đổi", "FFFFFF"), (268, "Học lại từ đầu mỗi lần", "Chi phí tăng mãi,\nphải lưu dữ liệu riêng tư lâu dài", "FFFFFF"), (496, "Học tiếp", "Chỉ dùng trạng thái đã học\n+ dữ liệu mới", GREEN)):
    s.box(x, 205, 184, 46, t, fill=ORANGE if t == "Học tiếp" else GREEN, size=13, bold=True); s.arrow(x + 92, 251, x + 92, 278); s.box(x, 278, 184, 62, c, fill="FFFFFF", size=11.5)

s = slide(1, "Phương pháp trước: nhận dạng trực tuyến LED-ARF [Chen2021]", """Nghiên cứu nền của em là luận án của Dong Chen. Chen xử lý cả ba khâu. Thứ nhất là phân đoạn: gom cảm biến theo vị trí bằng Fuzzy C-means rồi tìm điểm thay đổi. Thứ hai là phân lớp bằng TRANS-BiGRU. Thứ ba là học trực tuyến bằng LED-ARF, một rừng ngẫu nhiên tự thay cây khi dữ liệu trôi. Hạn chế với bài toán này: cần tọa độ cảm biến; cần nhãn đúng ngay sau từng sự kiện, điều không có trong nhà thật; mỗi tổ hợp hoạt động là một lớp nên số lớp tăng nhanh; và chỉ dừng ở mức đang làm gì, chưa có thói quen.""")
s.flow(["Phân đoạn\nFuzzy C-means + CPD", "Phân lớp\nTRANS-BiGRU", "Học trực tuyến\nLED-ARF", "Hoạt động\nhiện tại"], (2,), y=98, h=74)
s.eq([r"J(U,V)=\sum_{i}\sum_{j} U_{ij}^{\,m}\,\Vert X_i-V_j\Vert^2"], 40, 208, 220, 48, 13, title="Gom cảm biến theo tọa độ"); s.eq([r"W=\alpha\,W_{FP}+(1-\alpha)\,W_{DD}"], 40, 296, 220, 42, 13, title="Trọng số bộ phát hiện trôi")
s.bullets(["Phân đoạn **cần tọa độ** cảm biến.", "Học trực tuyến cần **nhãn đúng ngay sau từng sự kiện**.", "**Nhãn gộp**: mỗi tổ hợp hoạt động là một lớp (Tulum2: 122 lớp cho 16 hoạt động).", "Dừng ở **hoạt động hiện tại**, chưa có thói quen."], 296, 212, 400, 150)
s.text("{r|Hạn chế với bài toán}", 296, 190, 400, 20, 12, align=PP_ALIGN.LEFT, m=7)

s = slide(1, "Phương pháp trước: tập hợp theo khối Learn++.NSE [Elwe2011]", """Hướng thứ hai là học theo khối. Learn++.NSE cứ mỗi lô dữ liệu thì huấn luyện một bộ phân lớp mới và cho các bộ bỏ phiếu, bộ nào gần đây đoán tốt thì phiếu nặng hơn. Ưu điểm là nhãn chỉ cần đến theo lô, và mô hình cũ vẫn còn đó. Hạn chế: mỗi bộ chỉ có một trọng số chung. Một tuần có nhiều bữa ăn nhưng không có lần uống thuốc nào thì bộ học từ tuần đó vẫn được bỏ phiếu về việc uống thuốc. Ngoài ra, số bộ phân lớp tăng mãi.""")
for i in range(3):
    x = 40 + i * 120; s.box(x, 92, 96, 40, f"Lô dữ liệu {i + 1}", fill="FFFFFF", size=11); s.arrow(x + 48, 132, x + 48, 152); s.box(x, 152, 96, 40, f"Bộ phân lớp {i + 1}", size=11); s.arrow(x + 48, 192, x + 48, 216)
s.box(40, 216, 336, 36, "Bỏ phiếu có trọng số", fill=ORANGE, size=12, bold=True)
s.eq([r"W_k^t=\log\frac{1}{\bar\beta_k^t}", r"\beta_k^t=\frac{\epsilon_k^t}{1-\epsilon_k^t}"], 40, 284, 336, 80, 13, title="Trọng số theo sai số gần đây")
s.text("{g|Kế thừa}", 410, 92, 280, 20, 12, align=PP_ALIGN.LEFT, m=7); s.bullets(["Nhãn chỉ cần đến **theo lô**.", "Giữ mô hình cũ, hữu ích khi **nếp cũ quay lại**."], 410, 114, 290, 80)
s.text("{r|Hạn chế với bài toán}", 410, 208, 280, 20, 12, align=PP_ALIGN.LEFT, m=7); s.bullets(["**Một trọng số** cho mọi hoạt động, kể cả hoạt động bộ phân lớp chưa từng thấy.", "Số bộ phân lớp **tăng mãi**."], 410, 230, 290, 110)

s = slide(1, "Phương pháp trước: thích nghi thói quen CASAS/PAM [Rash2009]", """Hướng thứ ba học trực tiếp thói quen. Hệ thống CASAS gán cho mỗi mẫu hoạt động một giá trị tiềm năng Q. Gặp lại thì Q tăng, lâu không gặp thì Q giảm, xuống thấp thì xóa. Ý tưởng này gần với mục tiêu của em nhất. Nhưng nó dành cho nhà một người; chỉ có một giá trị nên giảm nhanh thì dễ quên, giảm chậm thì giữ mãi thói quen đã bỏ; và quên là xóa hẳn, khi nếp cũ quay lại phải học từ đầu.""")
fig, ax = plt.subplots(figsize=(4.6, 2.5)); q, Q = 0, []
for d in range(60):
    q = min(1, q + .3) - .03 if d < 20 or d >= 44 else max(0, q - .03); Q.append(q)
ax.plot(range(1, 61), Q, color="#" + NAVY, lw=2); ax.axhline(.7, color="#C9531D", ls="--", lw=1); ax.text(60, .72, "ngưỡng", ha="right", fontsize=8, color="#C9531D"); ax.axvspan(21, 44, color="#EDEFF3"); ax.text(32.5, .06, "không làm", ha="center", fontsize=8.5)
ax.set_ylim(0, 1.05); ax.set_xlabel("Ngày", fontsize=9); ax.set_ylabel("Giá trị tiềm năng Q", fontsize=9); ax.spines[["top", "right"]].set_visible(False); ax.tick_params(labelsize=8); fig.savefig(ROOT / "figures/pam.png", dpi=220, bbox_inches="tight"); plt.close(fig)
s.eq([r"Q\leftarrow Q+\alpha\,r", r"Q\leftarrow Q-\varepsilon\,\frac{\Delta t}{\theta}"], 40, 92, 336, 74, 14, title=None); s.pic(ROOT / "figures/pam.png", 40, 176, box=(336, 190), alt="Giá trị tiềm năng theo ngày")
s.text("{g|Kế thừa}", 410, 92, 280, 20, 12, align=PP_ALIGN.LEFT, m=7); s.bullets(["Tri thức **tăng khi gặp lại, giảm khi vắng**, không cần lưu dữ liệu cũ."], 410, 114, 290, 60)
s.text("{r|Hạn chế với bài toán}", 410, 188, 280, 20, 12, align=PP_ALIGN.LEFT, m=7); s.bullets(["Chỉ cho nhà **một người**.", "**Một giá trị**: giảm nhanh thì dễ quên, giảm chậm thì giữ mãi thói quen đã bỏ.", "Quên là **xóa hẳn**, nếp cũ quay lại phải học từ đầu."], 410, 210, 290, 140)

s = slide(1, "Mục tiêu bài toán", """Từ các hạn chế đó, mục tiêu của dự án là thiết kế kiến trúc PHCL, viết tắt của Per-resident Habit Continual Learning, với bốn yêu cầu: gắn thói quen với từng người; học tiếp mà không đọc lại lịch sử; chịu được nhãn đến trễ; và cân bằng giữa nhận cái mới và giữ cái cũ. Đóng góp chính là bản thiết kế, phần cài đặt và thực nghiệm để kiểm chứng thiết kế.""")
s.text("Nghiên cứu phương pháp {b|học liên tục}\n{g|thói quen của từng cư dân} trong {o|nhà thông minh nhiều người}", 60, 84, 600, 46, 14.5, bold=True)
s.text("Per-resident Habit Continual Learning (PHCL)", 60, 168, 600, 30, 18, bold=True)
for i, t in enumerate(("Gắn thói quen\nvới từng cư dân", "Học tiếp, không đọc\nlại toàn bộ lịch sử", "Chịu được nhãn\nđến trễ theo tuần", "Cân bằng\nổn định và mềm dẻo")):
    x = 52 + i * 159; s.rect(x, 262, 140, 60, GREEN, t, size=11.5); s.arrow(250 + i * 73, 200, x + 70, 262)

# ------------------------------------------------------------------ Tổng quan
s = slide(2, "Từ hạn chế đến hiệu chỉnh", """Bảng này tóm tắt cách em đi đến thiết kế. Mỗi dòng là một kỹ thuật đã có, hạn chế của nó với bài toán, và phần hiệu chỉnh trong PHCL. Phân đoạn của Chen cần tọa độ thì em học quan hệ gần nhau từ dữ liệu. ARF cần nhãn tức thời thì em học theo tuần với nhãn trễ. Learn++ một trọng số chung thì em tách trọng số theo từng hoạt động. PAM một độ mạnh và xóa hẳn thì em dùng hai độ mạnh và trạng thái ngủ.""")
s.table([["Kỹ thuật cơ sở", "Hạn chế với bài toán", "Hiệu chỉnh trong PHCL"],
         ["Fuzzy C-means + CPD\n[Chen2021]", "Cần tọa độ cảm biến; tách cứng theo vị trí", "**Đồ thị cảm biến** học từ dữ liệu; vị trí là đặc trưng"],
         ["LED-ARF\n[Chen2021]", "Cần nhãn tức thời; nhãn gộp; dừng ở hoạt động", "**Học theo tuần**, nhãn trễ, đa nhãn; thêm tầng thói quen"],
         ["Learn++.NSE\n[Elwe2011]", "Một trọng số cho mọi lớp; số bộ tăng mãi", "**Trọng số theo từng hoạt động**; tối đa 5 chuyên gia"],
         ["CASAS/PAM\n[Rash2009]", "Một người; một giá trị; quên là xóa", "Nút theo cư dân; **hai độ mạnh**; **trạng thái ngủ**"]], 24, 92, 672, (1.5, 2.6, 2.9), rowh=50, size=11.5)

s = slide(2, "PHCL - Per-resident Habit Continual Learning", """Đây là kiến trúc tổng thể. Dữ liệu đi từ trái sang phải. Tầng 1 biến sự kiện thô thành vector đặc trưng, dùng đồ thị cảm biến học từ dữ liệu. Tầng 2 nhận dạng ai đang làm gì, bằng một tập chuyên gia, mỗi chuyên gia học từ một tuần. Tầng 3 là bộ nhớ thói quen, mỗi nút là một thói quen của một người. Hai mũi tên đứt ở dưới là hai vòng học tiếp: tầng 2 học mỗi tuần khi có nhãn, tầng 3 học mỗi ngày và không cần nhãn.""")
s.box(10, 160, 76, 74, "Dòng sự kiện\ntrộn của\nhai cư dân", fill="FFFFFF", size=10)
s.group(104, 98, 132, 210, "Tầng 1. Biểu diễn"); s.box(115, 122, 110, 62, "Đồ thị cảm biến\n(học từ chuyển tiếp)", size=10); s.box(115, 222, 110, 62, "Vector đặc trưng\ncửa sổ 20 sự kiện,\ntỉ lệ nhảy xa", size=10); s.arrow(170, 184, 170, 222)
s.group(258, 98, 198, 210, "Tầng 2. Nhận dạng học tiếp")
for i, t in enumerate(("Chuyên gia\ntuần b", "Chuyên gia\ntuần b+1", "…")): s.box(268 + i * 61, 114, 56, 46, t, fill=BLUE, size=8.5); s.arrow(296 + i * 61, 160, 296 + i * 61, 186)
s.box(268, 186, 178, 40, "Kết hợp theo\ntừng hoạt động", fill=BLUE, size=10); s.box(268, 252, 178, 40, "Giải mã thành lần thực hiện\n(ai, việc gì, lúc nào)", fill=BLUE, size=10); s.arrow(357, 226, 357, 252)
s.group(478, 98, 142, 210, "Tầng 3. Bộ nhớ thói quen"); s.box(489, 116, 120, 62, "Nút: giờ, độ mạnh dài/\nngắn hạn, trạng thái", fill=ORANGE, size=10); s.box(489, 214, 120, 76, "Ghép → cập nhật\n→ chèn → gộp\n→ ngủ / xóa", fill=ORANGE, size=10); s.arrow(549, 178, 549, 214, both=True)
s.box(640, 160, 70, 74, "Thói quen\ncủa từng\nngười", fill="FFFFFF", size=10.5, bold=True, color=NAVY)
for a, b, y in ((86, 104, 197), (236, 258, 253), (456, 478, 272), (620, 640, 197)): s.arrow(a, y, b, y, color=NAVY, w=1.5)
s.box(268, 338, 178, 32, "Nhãn tuần (đến trễ) + bộ đệm", fill="FFFFFF", size=10, dash=True); s.arrow(357, 338, 357, 308, dash=True, color="C9531D", w=1.5); s.text("{r|mỗi tuần}", 362, 314, 70, 16, 10, align=PP_ALIGN.LEFT)
s.box(489, 338, 120, 32, "Trạng thái hôm trước", fill="FFFFFF", size=10, dash=True); s.arrow(549, 338, 549, 308, dash=True, color="C9531D", w=1.5); s.text("{r|mỗi ngày}", 554, 314, 70, 16, 10, align=PP_ALIGN.LEFT)

s = slide(2, "Hai vòng học tiếp", """Vì sao lại hai vòng? Vì hai thứ thay đổi với tốc độ khác nhau và cần tín hiệu khác nhau. Quan hệ giữa cảm biến và hoạt động thay đổi chậm nhưng cần nhãn, nên học theo tuần. Giờ giấc thay đổi nhanh và chỉ cần kết quả nhận dạng, nên học theo ngày. Nếu gộp làm một thì mỗi lần đổi giờ uống thuốc lại phải chờ nhãn. Tách ra như vậy thì tuần nào thiếu nhãn, bộ nhớ vẫn học tiếp.""")
s.text("Thời gian", 20, 88, 70, 18, 11, bold=True); s.arrow(92, 97, 696, 97, color=NAVY, w=1.5)
s.text("Tầng 3\n{o|mỗi ngày}", 14, 112, 76, 40, 11, bold=True); s.text("Tầng 2\n{b|mỗi tuần}", 14, 172, 76, 40, 11, bold=True)
s.rect(96, 112, 176, 40, "EDEFF3", "Khởi tạo: 14 ngày đầu, có nhãn", size=10.5); s.rect(96, 172, 176, 40, BLUE, "Chuyên gia 1", size=10.5)
for w in range(3):
    for d in range(7): s.rect(280 + w * 138 + d * 18.6, 112, 16, 40, ORANGE, line=None)
    s.rect(280 + w * 138, 172, 128, 40, "FFFFFF", f"Dự đoán tuần {w + 3}", size=10, dash=True); s.arrow(408 + w * 138, 212, 408 + w * 138, 232, color="C9531D", w=1.4); s.text("{r|nhãn về → học}", 340 + w * 138, 231, 112, 16, 9.5)
s.table([["", "Tầng 2: nhận dạng", "Tầng 3: thói quen"], ["Cái gì thay đổi", "Quan hệ cảm biến - hoạt động (chậm)", "Giờ giấc, tần suất (nhanh)"], ["Cần nhãn?", "Có, đến trễ một tuần", "**Không**"], ["Trạng thái giữ lại", "Tối đa 5 chuyên gia + bộ đệm cố định", "Tập nút thói quen"]], 40, 262, 640, (1.3, 2.7, 2.2), rowh=26, size=11)

# ------------------------------------------------------------------ Phương pháp
s = slide(3, "Dữ liệu đầu vào", """Đầu vào là nhật ký của cảm biến chuyển động. Đây là trích đoạn thật ngày đầu tiên ở nhà Cairo: lúc 6 giờ 19, cảm biến M024 và M021 ở khu bếp bật, kèm nhãn R2 uống thuốc bắt đầu, và hơn một phút sau kết thúc. Nhãn chỉ dùng để huấn luyện và chấm điểm. Khi chạy, hệ thống chỉ thấy thời điểm và mã cảm biến, không có tên người.""")
s.table([["Thời điểm", "Cảm biến", "Trạng thái", "Nhãn (chỉ để học và chấm)"], ["06:19:50", "M024", "ON", "R2_Take_Medicine begin"], ["06:19:51", "M021", "ON", ""], ["…", "…", "…", ""], ["06:21:23", "M021", "OFF", "R2_Take_Medicine end"]], 40, 88, 640, (1.3, 1.2, 1.2, 2.6), rowh=26, size=12, left=())
s.text("Trích nhật ký nhà Cairo, ngày 10/06/2009", 40, 222, 640, 18, 10.5, bold=True)
s.arrow(360, 244, 360, 266, color=NAVY, w=1.5); s.eq([r"e_i=(t_i,\ s_i),\qquad s_i\in S"], 220, 268, 280, 40, 15)
s.text("Mỗi sự kiện chỉ gồm **thời điểm** và **cảm biến**, {r|không có tên người}", 60, 318, 600, 28, 13)

s = slide(3, "Tiền xử lý", """Tiền xử lý gồm năm bước: sắp xếp theo thời gian; ghép dòng bắt đầu và kết thúc thành lần thực hiện, tiền tố R1, R2 cho biết người làm; bỏ ngày thiếu dữ liệu; chỉ giữ sự kiện ON vì OFF lặp lại thông tin, còn nhiệt độ không chỉ ra vị trí; cuối cùng gán nhãn cho từng sự kiện, một sự kiện có thể có nhiều nhãn vì hai người làm hai việc cùng lúc.""")
L = ["Sắp xếp theo thời gian", "Ghép begin - end thành lần thực hiện", "Bỏ ngày thiếu dữ liệu (< 20% trung vị)", "Giữ sự kiện chuyển động ON", "Gán nhãn từng sự kiện (đa nhãn)"]
for i, t in enumerate(L):
    s.box(40, 82 + i * 59, 290, 40, t, size=12)
    if i < 4: s.arrow(185, 122 + i * 59, 185, 141 + i * 59)
s.text("Ví dụ đa nhãn: hai người làm hai việc cùng lúc", 365, 84, 330, 18, 11.5, bold=True)
for y, t, a, b, c in ((118, "R1 thức dậy", 440, 590, BLUE), (152, "R2 uống thuốc", 530, 660, "FCE5CD")): s.text(t, 350, y, 86, 24, 10.5, align=PP_ALIGN.RIGHT); s.rect(a, y + 3, b - a, 18, c)
for x in (455, 480, 548, 572, 612, 645): s.rect(x - 3, 190, 6, 6, NAVY, shape=MSO_SHAPE.OVAL, line=None)
s.arrow(440, 193, 690, 193); s.text("sự kiện", 350, 183, 86, 20, 10.5, align=PP_ALIGN.RIGHT); s.rect(538, 112, 44, 92, None, line="C9531D", dash=True, lw=1.25); s.text("{r|hai nhãn cùng đúng}", 480, 208, 160, 18, 10.5)
s.eq([r"y_i\in\{0,1\}^K,\quad y_{ik}=1\ \ \Leftrightarrow\ \ t_i\in[\mathrm{begin}_k,\ \mathrm{end}_k]"], 365, 250, 330, 44, 13)
s.text("k là một cặp **(cư dân, hoạt động)**, nên tên người nằm sẵn trong nhãn", 365, 302, 330, 40, 11.5)

s = slide(3, "Tầng 1: đồ thị cảm biến học từ dữ liệu", """Chen cần tọa độ cảm biến. Em thay bằng hành vi di chuyển: hai cảm biến gần nhau thì người đi từ cái này thường chạm cái kia ngay sau đó. Nối hai cảm biến nếu ít nhất 8 phần trăm số lần chuyển tiếp trong vòng 5 giây đi qua cặp đó. Ngưỡng này loại các chuyển tiếp giả do hai người đi ở hai nơi. Bên phải là đồ thị học từ 14 ngày đầu của Cairo, mỗi màu là một vùng. So với sơ đồ thật, chỉ số Rand hiệu chỉnh là 0,69.""")
s.bullets(["Hai cảm biến gần nhau thường bật **liên tiếp trong 5 giây**.", "Nối cạnh khi tỉ lệ chuyển tiếp **từ 8%**, loại chuyển tiếp giả do hai người ở hai nơi.", "Gom **vùng** bằng phân cụm phổ."], 14, 84, 300, 140)
s.eq([r"(u,v)\in E\ \Leftrightarrow\ \max\left(\frac{n_{uv}}{\sum_k n_{uk}},\ \frac{n_{uv}}{\sum_k n_{vk}}\right)\geq 0.08"], 24, 236, 290, 60, 13)
s.text("Không cần sơ đồ nhà. So với sơ đồ thật: **ARI 0,69**", 24, 306, 290, 34, 11.5)
s.pic(ROOT / "figures/topology.png", 328, 78, box=(376, 272), alt="Đồ thị cảm biến nhà Cairo"); s.text("Đồ thị cảm biến nhà Cairo, học từ 14 ngày đầu", 328, 354, 376, 18, 10.5, bold=True)

s = slide(3, "Tầng 1: vector đặc trưng", """Mỗi sự kiện được mô tả bằng 20 sự kiện gần nhất, chỉ nhìn quá khứ. Đặc trưng cho biết vừa đi qua đâu, đang ở vùng nào, mấy giờ, nhịp đi nhanh hay chậm. Riêng tỉ lệ nhảy xa là chỗ kế thừa ý của Chen: một người khó đi qua ba bước trên đồ thị trong 10 giây, nên nếu thấy điều đó nhiều lần thì có lẽ đang có hai người. Khác với Chen, em không dùng nó làm luật tách cứng mà để mô hình tự học nên tin đến đâu.""")
s.table([["Nhóm đặc trưng", "Cho biết"], ["Tần suất cảm biến trong cửa sổ 20 sự kiện", "Vừa đi qua những đâu"], ["Cảm biến, vùng hiện tại", "Đang ở đâu"], ["sin, cos của giờ; cuối tuần", "Thời điểm, liên tục qua nửa đêm"], ["Độ dài cửa sổ, khoảng cách sự kiện", "Nhịp di chuyển"], ["**Tỉ lệ nhảy xa**", "**Dấu hiệu có hơn một người**"]], 24, 84, 400, (2.1, 1.7), rowh=30, size=11, hl=(5,))
s.text("Nhảy xa", 450, 80, 246, 18, 12, bold=True)
for i, (x, c) in enumerate(((462, BLUE), (520, "FFFFFF"), (578, "FFFFFF"), (636, "FCE5CD"))):
    s.rect(x, 108, 36, 36, c, ("A", "", "", "B")[i], size=12, shape=MSO_SHAPE.OVAL, bold=True)
    if i < 3: s.arrow(x + 36, 126, x + 58, 126)
s.text("A và B cách **3 bước**, bật cách nhau **≤ 10 giây**\n→ khó là cùng một người", 446, 152, 254, 40, 11)
s.eq([r"j_i=\frac{1}{20}\sum_{k=i-19}^{i}\mathbf{1}\left[\mathrm{hop}(s_{k-1},s_k)\geq 3\ \wedge\ \Delta t_k\leq 10\right]"], 446, 206, 254, 58, 13)
s.text("Vị trí là {g|đặc trưng để mô hình học}, không phải {r|luật tách cứng}", 60, 296, 600, 34, 14, bold=True)

F2 = ["Đo từng\nchuyên gia", "Huấn luyện\nchuyên gia mới", "Giới hạn\n5 chuyên gia", "Cập nhật\nbộ đệm"]
s = slide(3, "Tầng 2: học tiếp một tuần - đo trước, học sau", """Sang tầng 2. Khi nhãn của tuần mới về, có bốn bước. Bước đầu tiên quan trọng nhất: đo trước, học sau. Các chuyên gia hiện có được chấm trên tuần mới khi chưa ai học từ nó. Nhờ vậy điểm q và ngưỡng theta phản ánh khả năng đoán dữ liệu chưa thấy. Điểm được giữ riêng cho từng hoạt động, và chỉ cập nhật với hoạt động có mặt trong tuần.""")
s.box(32, 80, 96, 30, "Tuần mới (X, Y)", fill="FFFFFF", size=10.5); c, yb = s.flow(F2, (0,), y=138, h=78, title="Khi nhãn của tuần về"); s.arrow(80, 110, c[0] - 30, 154)
s.eq([r"q_{bk}\leftarrow\frac{1}{2}q_{bk}+\frac{1}{2}\,F1_{bk}", r"\theta_k\leftarrow\frac{1}{2}\theta_k+\frac{1}{2}\,\mathrm{arg\,max}_{\theta}\ F1_k(\theta)"], 32, 262, 300, 92, 14); s.elbow([(c[0], 262), (c[0], yb)])
s.bullets(["$q_{bk}$: chuyên gia b giỏi đến đâu **với riêng hoạt động k**.".replace("$q_{bk}$", "q"), "θ: ngưỡng quyết định của hoạt động k.", "Chấm **trước khi học**, nên phản ánh dữ liệu chưa thấy.", "Hoạt động vắng trong tuần: **giữ nguyên** điểm cũ."], 350, 262, 350, 110, size=12, gap=4)

s = slide(3, "Tầng 2: huấn luyện chuyên gia mới và bộ đệm phát lại", """Bước hai, huấn luyện một rừng nhỏ 50 cây trên dữ liệu tuần mới cộng với bộ đệm. Bước ba, nếu quá năm chuyên gia thì bỏ chuyên gia yếu và cũ nhất. Bước bốn, cập nhật bộ đệm: giữ tối đa 400 mẫu cho mỗi hoạt động và 2.000 mẫu nền. Chọn theo từng hoạt động nên việc hiếm như uống thuốc không bị lấn át. Sau đó dữ liệu thô của tuần được bỏ đi, nên bộ nhớ không tăng theo thời gian.""")
c, yb = s.flow(F2, (1, 2, 3), y=98, h=78, title="Khi nhãn của tuần về")
s.box(40, 220, 150, 46, "Dữ liệu tuần mới", fill="FFFFFF", size=12); s.box(40, 296, 150, 52, "Bộ đệm phát lại\n(kích thước cố định)", fill=ORANGE, size=11.5); s.text("+", 100, 268, 30, 26, 18, bold=True)
s.arrow(190, 244, 236, 272); s.arrow(190, 320, 236, 292); s.box(236, 256, 130, 50, "Rừng ngẫu nhiên\n50 cây", fill=BLUE, size=12)
s.bullets(["Bộ đệm giữ **400 mẫu cho mỗi hoạt động** và 2.000 mẫu nền: việc hiếm như uống thuốc không bị lấn át.", "Quá 5 chuyên gia thì bỏ chuyên gia có điểm × suy giảm nhỏ nhất.", "Xong tuần, **dữ liệu thô được bỏ đi**."], 392, 214, 306, 150, size=12)

s = slide(3, "Tầng 2: kết hợp theo từng hoạt động", """Khi dự đoán, các chuyên gia được kết hợp có trọng số, và trọng số tính riêng cho từng hoạt động. Ví dụ trong hình, chuyên gia tuần 2 chưa từng thấy việc uống thuốc nên trọng số bằng 0, không kéo xác suất uống thuốc xuống. Chuyên gia càng cũ thì trọng số càng giảm, với hằng số 4 tuần. Đây là điểm khác với Learn++.NSE.""")
s.text("Chuyên gia", 30, 84, 110, 20, 11, bold=True); s.text("Điểm q của từng chuyên gia với từng hoạt động", 150, 66, 330, 16, 10.5)
for j, t in enumerate(("Thức dậy", "Uống thuốc", "Ăn tối")): s.text(t, 150 + j * 112, 84, 106, 20, 11, bold=True)
for i, v in enumerate(((.7, .4, .8), (.6, 0, .7), (.8, .5, .6))):
    y = 108 + i * 46; s.box(30, y, 110, 38, f"tuần {i + 1}", fill=BLUE, size=12)
    for j, q in enumerate(v): s.rect(150 + j * 112, y, 106, 38, {.8: "6F9FD8", .7: "8DB4E2", .6: "ABC8EA", .5: "C6DAF1", .4: "DCE8F6"}.get(q, "FFFFFF"), f"{q:.1f}".replace(".", ",") if q else "{r|chưa học}", size=12, dash=not q)
s.arrow(486, 173, 530, 173, color=NAVY, w=1.5); s.box(532, 148, 150, 50, "Kết hợp **theo**\n**từng hoạt động**", fill=ORANGE, size=12.5)
s.text("Chuyên gia tuần 2 không được\n\"bỏ phiếu\" về việc uống thuốc", 506, 208, 204, 36, 10.5)
s.eq([r"p_k(x)=\frac{\sum_b w_{bk}\,p_{bk}(x)}{\sum_b w_{bk}}"], 60, 276, 220, 78, 16); s.eq([r"w_{bk}=q_{bk}\,e^{-(B-b)/\tau}", r"w_{bk}=0"], 300, 276, 190, 78, 15)
s.text("nếu b đã học k\n\nnếu b chưa từng thấy k", 496, 288, 200, 66, 11, align=PP_ALIGN.LEFT)

s = slide(3, "Tầng 2: giải mã thành lần thực hiện", """Đầu ra của tầng 2 là xác suất cho từng sự kiện. Để chuyển sang tầng 3, em làm trơn bằng trung bình 5 sự kiện gần nhất, so với ngưỡng, rồi nối các sự kiện dương cách nhau không quá 10 phút thành một lần thực hiện. Tầng 3 chỉ cần giờ bắt đầu của lần đó, ví dụ ăn sáng lúc 7 giờ 05.""")
s.flow(["Xác suất\ntừng sự kiện", "Làm trơn\n5 sự kiện gần nhất", "So với ngưỡng θ", "Nối nếu cách\n≤ 10 phút", "Lần thực hiện"], (4,), y=98, h=78)
s.arrow(90, 262, 640, 262, color=NAVY, w=1.5)
for x, t, on in ((120, "06:58", 0), (200, "07:05", 1), (250, "07:08", 1), (340, "07:15", 1), (560, "07:40", 0)): s.rect(x - 6, 256, 12, 12, "F29D30" if on else "BFC4CE", shape=MSO_SHAPE.OVAL, line=None); s.text(t, x - 25, 270, 50, 16, 10)
s.rect(186, 238, 170, 52, None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, dash=True, line="C9531D", lw=1.5); s.arrow(271, 290, 271, 314, color="C9531D", w=1.5); s.box(150, 314, 242, 36, "(H, ăn sáng, 07:05)", fill=ORANGE, size=13, bold=True)
s.text("chấm cam: sự kiện được nhận là \"ăn sáng\"", 410, 318, 270, 28, 11, align=PP_ALIGN.LEFT)

s = slide(3, "Tầng 3: cấu trúc một nút thói quen", """Tầng 3 là phần thiết kế mới của dự án. Bộ nhớ là một tập nút, mỗi nút là một thói quen của một người. Nút có giờ điển hình, độ mạnh dài hạn, độ mạnh ngắn hạn, tuổi, số lần ghép và trạng thái. Điểm khác chính so với CASAS/PAM là hai dòng tô vàng: tách làm hai độ mạnh, để trả lời riêng hai câu hỏi: đây có phải thói quen lâu năm không, và dạo này còn làm không. Ý tưởng hai thước đo này lấy từ sai số dài hạn, ngắn hạn của mạng LLCS.""")
s.rect(62, 176, 62, 62, ORANGE, shape=MSO_SHAPE.OVAL); s.text("Nút thói quen\n**(R2, uống thuốc)**", 28, 244, 130, 40, 11.5); s.arrow(124, 207, 186, 207, color="000000", w=1.25)
s.table([["c", "Giờ điển hình, trên vòng 24 giờ", "Nội dung của thói quen"], ["s^(L)", "Độ mạnh **dài hạn** (T = 21 ngày)", "Đây có phải thói quen lâu năm?"], ["s^(S)", "Độ mạnh **ngắn hạn** (T = 5 ngày)", "Dạo này còn làm không?"], ["A", "Tuổi: số ngày từ khi tạo", "Tránh kết luận vội"], ["h", "Số lần được ghép", "Tốc độ học của giờ c"], ["z", "Trạng thái: ứng viên, hoạt động, ngủ", "Có báo ra ngoài hay không"]], 186, 92, 506, (.45, 2.4, 2.1), rowh=38, size=12, left=(1, 2), head=False)
s.text("Đọc được ngay: **\"R2 thường uống thuốc khoảng 07:10\"**", 60, 334, 600, 28, 13)

F3 = ["1. Ghép", "2. Cập nhật", "3. Chèn", "4. Gộp", "5. Chuyển\ntrạng thái"]
s = slide(3, "Tầng 3: học tiếp một ngày - bước 1, ghép", """Cuối mỗi ngày, bộ nhớ chạy năm bước. Bước 1, ghép các lần thực hiện hôm nay với các nút đang có. Chênh lệch giờ tính trên vòng 24 giờ, để 23 giờ 50 và 0 giờ 10 chỉ cách nhau 20 phút. Dùng thuật toán Hungary để ghép một-một sao cho tổng chênh lệch nhỏ nhất, chỉ chấp nhận lệch dưới 30 phút. Một lần uống thuốc không thể tính cho hai thói quen.""")
c, yb = s.flow(F3, (0,), title="Cuối mỗi ngày"); s.eq([r"\delta(h,c)=((h-c+12)\ \mathrm{mod}\ 24)-12", r"|\delta|\leq 30\ \mathrm{min}"], 32, 226, 300, 84, 14); s.elbow([(c[0], 226), (c[0], yb)])
s.text("Ghép một-một bằng thuật toán Hungary [Kuhn1955]", 32, 318, 300, 34, 11)
for y, t, f in ((214, "nút 07:02", ORANGE), (262, "nút 12:10", ORANGE), (310, "nút 18:05", ORANGE)): s.box(400, y, 96, 32, t, fill=f, size=11)
for y, t, f in ((214, "07:15", "FFFFFF"), (262, "15:30", "FFFFFF"), (310, "17:50", "FFFFFF")): s.box(590, y, 86, 32, t, fill=f, size=11)
s.arrow(496, 230, 590, 230, color=NAVY, w=1.5, both=True); s.arrow(496, 326, 590, 326, color=NAVY, w=1.5, both=True); s.text("+13 phút", 500, 212, 86, 16, 10); s.text("-15 phút", 500, 308, 86, 16, 10); s.text("{r|không ghép}", 500, 268, 86, 18, 10)
s.text("Nút đang có", 388, 194, 120, 16, 10.5, bold=True); s.text("Hôm nay", 580, 194, 106, 16, 10.5, bold=True)

s = slide(3, "Tầng 3: bước 2, cập nhật nút", """Bước 2, cập nhật. y bằng 1 nếu hôm nay có làm, bằng 0 nếu không. Hai độ mạnh là trung bình mũ của y với hai hằng số thời gian: 21 ngày và 5 ngày. Nút còn trẻ thì trung bình mũ thấp giả tạo, nên em chia cho hệ số hiệu chỉnh theo tuổi. Giờ điển hình dịch dần về phía quan sát mới, lúc đầu học nhanh, về sau học chậm nhưng không bao giờ bằng 0, để vẫn bám theo khi giờ giấc trôi dần.""")
c, yb = s.flow(F3, (1,), title="Cuối mỗi ngày")
s.eq([r"s^{L}\leftarrow e^{-1/T_L}\,s^{L}+(1-e^{-1/T_L})\,y", r"s^{S}\leftarrow e^{-1/T_S}\,s^{S}+(1-e^{-1/T_S})\,y"], 32, 222, 316, 74, 14, title=None); s.elbow([(c[1], 222), (c[1], yb)])
s.text("Độ mạnh dài hạn, ngắn hạn", 32, 298, 316, 16, 10.5, bold=True)
s.eq([r"\hat s=\frac{s}{1-e^{-A/T}}"], 372, 206, 150, 56, 14); s.text("Hiệu chỉnh nút còn trẻ", 366, 264, 162, 16, 10.5, bold=True)
s.eq([r"c\leftarrow c+\eta\,\delta(h,c)", r"\eta=\max(\eta_{\min},\,1/h)"], 544, 206, 150, 56, 13); s.text("Giờ điển hình", 544, 264, 150, 16, 10.5, bold=True)
s.text("Làm đều với xác suất p mỗi ngày → hai độ mạnh tiến về **p**,\nnên \"độ mạnh ≥ φ\" chính là định nghĩa thói quen ở dạng học tiếp", 60, 326, 600, 40, 12)

s = slide(3, "Tầng 3: bước 3 và 4, chèn và gộp", """Bước 3, lần thực hiện không ghép được và cách mọi nút hơn 30 phút thì tạo một nút ứng viên. Ứng viên chưa phải thói quen, chỉ là giả thuyết chờ xác nhận, nên làm một lần không thành thói quen giả. Bước 4, hai nút trôi lại gần nhau dưới 30 phút thì gộp, giữ nút mạnh hơn. Có một ngoại lệ: nút yếu nhưng ngắn hạn mạnh hơn thì không gộp, vì đó có thể là thói quen vừa dời giờ.""")
c, yb = s.flow(F3, (2, 3), title="Cuối mỗi ngày")
s.group(32, 214, 316, 136, "Chèn"); s.box(50, 232, 100, 34, "nút 12:10", fill=ORANGE, size=11); s.box(228, 232, 100, 34, "hôm nay 15:30", fill="FFFFFF", size=11); s.text("cách > 30 phút", 146, 238, 86, 20, 9.5); s.arrow(278, 266, 278, 290); s.box(222, 290, 112, 42, "nút mới 15:30\n{m|ứng viên}", fill="EDEFF3", size=11); s.text("Chỉ là giả thuyết, chờ các ngày sau xác nhận", 46, 288, 166, 46, 11)
s.group(372, 214, 316, 136, "Gộp"); s.box(390, 232, 112, 36, "nút 07:02, mạnh", fill=ORANGE, size=10.5); s.box(558, 232, 112, 36, "nút 07:25, yếu", fill="FCE5CD", size=10.5); s.text("< 30'", 503, 240, 54, 20, 10); s.arrow(446, 268, 446, 290); s.box(390, 290, 112, 40, "nút 07:02", fill=ORANGE, size=11); s.text("Không gộp nếu nút yếu đang được dùng nhiều hơn (thói quen vừa dời giờ)", 510, 284, 172, 54, 10.5)

s = slide(3, "Tầng 3: bước 5, chuyển trạng thái", """Bước 5 là chuyển trạng thái. Nút mới là ứng viên. Đủ 5 ngày tuổi và đủ mạnh thì thành hoạt động, lúc này mới được báo là thói quen. Nếu ngắn hạn xuống dưới 0,2, tức mấy ngày gần đây hầu như không làm, thì nút đi ngủ: không báo nữa nhưng giữ nguyên nội dung. Làm lại vài ngày thì nút thức dậy ngay, không phải học lại từ đầu. Ngủ quá 60 ngày mới xóa. Đây là cách thiết kế trả lời mâu thuẫn ổn định và mềm dẻo.""")
for x, t, f in ((132, "Ứng viên", "EDEFF3"), (346, "Hoạt động", ORANGE), (560, "Ngủ", BLUE)): s.rect(x, 124, 92, 92, f, t, size=13, shape=MSO_SHAPE.OVAL, bold=True)
s.text("được báo là thói quen", 310, 100, 164, 18, 10.5, italic=True); s.text("giữ nội dung, không báo", 524, 100, 166, 18, 10.5, italic=True)
s.text("lần làm mới,\nchưa có nút gần", 18, 132, 108, 32, 10.5); s.arrow(30, 170, 130, 170, color=NAVY, w=1.5)
s.arrow(224, 170, 344, 170, color=NAVY, w=1.5); s.text("từ 5 ngày tuổi và\ndài hạn ≥ φ hoặc\nngắn hạn ≥ φ + 0,15", 222, 118, 124, 48, 10)
s.arrow(436, 152, 562, 152, color=NAVY, w=1.5); s.text("ngắn hạn < 0,2", 440, 132, 118, 18, 10.5)
s.arrow(562, 188, 436, 188, color="C9531D", w=1.5); s.text("{r|ngắn hạn ≥ φ - 0,1}\n{r|nhớ lại, không học lại}", 434, 192, 130, 32, 10.5)
for x, t in ((178, "cả hai độ mạnh < 0,15"), (606, "ngủ quá 60 ngày")): s.arrow(x, 216, x, 258, color="8A8D96", w=1.2); s.box(x - 36, 260, 72, 28, "Xóa", fill="FFFFFF", size=11); s.text(t, x - 148, 228, 140, 18, 10.5, color="6B7280", align=PP_ALIGN.RIGHT)
s.text("φ = 0,4 được chọn trên nửa đầu dữ liệu", 250, 262, 250, 20, 10.5)
s.box(40, 318, 310, 46, "**Mềm dẻo:** nút ngủ không còn được báo\nlà thói quen hiện tại", fill=GREEN, size=11.5); s.box(370, 318, 310, 46, "**Ổn định:** nội dung nút vẫn còn,\nquay lại thì nhớ ngay", fill=BLUE, size=11.5)

s = slide(3, "Ví dụ: R2 đổi giờ uống thuốc rồi quay lại", """Em chạy thử với tình huống: R2 uống thuốc lúc 7 giờ, từ ngày 21 chuyển sang 9 giờ, từ ngày 36 trở lại 7 giờ. Nút 9 giờ được nhận ở ngày 25, sau năm ngày. Nút 7 giờ ngủ ở ngày 28, nhưng độ mạnh dài hạn vẫn là 0,57. Khi R2 quay lại 7 giờ, nút này thức dậy ở ngày 37, chỉ hai ngày, nhanh hơn học mới. Đổi lại, có vài ngày chuyển tiếp hệ thống báo cả hai giờ.""")
tr = md("TRACE"); s.table([["Ngày", "Giờ làm", "Nút 7 giờ\n(dài / ngắn hạn)", "Trạng thái", "Nút 9 giờ\n(dài / ngắn hạn)", "Trạng thái"]] + [r for r in tr[1:] if r[0] in ("20", "21", "25", "28", "35", "36", "37", "43")], 24, 80, 672, (.7, 1, 1.7, 1.2, 1.7, 1.2), rowh=25.5, size=11, left=(), hl=(3, 4, 7))
s.text("Học mới: {o|5 ngày}      Cho ngủ: {b|8 ngày}      Nhớ lại: {g|2 ngày}", 60, 334, 600, 30, 15, bold=True)

# ------------------------------------------------------------------ Thực nghiệm
s = slide(4, "Lựa chọn dữ liệu", """Dữ liệu được chọn theo đúng yêu cầu của bài toán: có hai người ở, chỉ dùng cảm biến môi trường, sinh hoạt tự nhiên không theo kịch bản, kéo dài nhiều tuần để có nhiều lần cập nhật, và nhãn có ghi người làm. Ba nhà Cairo, Tulum1 và Tulum2 của bộ CASAS đáp ứng các tiêu chí này. Cairo có một nửa số lần thực hiện ghi rõ người làm nên là nhà chính để xét theo từng người. Tulum2 dài nhất và nhiều hoạt động song song nhất, dùng để kiểm tra học tiếp lâu dài.""")
for i, t in enumerate(("Hai người\ncùng ở", "Chỉ cảm biến\nmôi trường", "Sinh hoạt\ntự nhiên", "Kéo dài\nnhiều tuần", "Nhãn có\nghi người")): s.box(30 + i * 134, 82, 122, 48, t, size=11.5, bold=True); s.arrow(91 + i * 134, 130, 91 + i * 134, 150)
s.table(md("T_DATA"), 30, 152, 658, (1, .8, 1.1, 1.1, 1.1, 1.1, 1, 1.1), rowh=32, size=11, hl=())
s.text("Ba nhà hai người trong bộ dữ liệu CASAS [Cook2013]", 30, 290, 658, 18, 11, bold=True)
s.text("**Cairo**: xét thói quen từng người    |    **Tulum1**: nhịp sinh hoạt dày    |    **Tulum2**: dài nhất, nhiều việc song song", 20, 322, 680, 30, 11.5)

s = slide(4, "Cách đánh giá", """Nguyên tắc chung là dự đoán trước, chấm điểm, rồi mới học. Tầng 2 được chấm bằng macro-F1 trên tuần kế tiếp, để hoạt động hiếm có trọng lượng như hoạt động phổ biến. Tầng 3 trên dữ liệu thật được chấm bằng khả năng dự báo ngày kế tiếp: thói quen học tới hôm nay, ngày mai có xảy ra đúng giờ, lệch không quá 30 phút hay không. Tham số của mọi phương pháp đều chọn trên nửa đầu dữ liệu, nửa sau chỉ để báo cáo.""")
for i, (t, f) in enumerate((("Dự đoán", BLUE), ("Chấm điểm", ORANGE), ("Học tiếp", GREEN))):
    s.box(130 + i * 165, 80, 130, 36, t, fill=f, size=13, bold=True)
    if i < 2: s.arrow(260 + i * 165, 98, 295 + i * 165, 98, w=1.5)
s.table([["Thí nghiệm", "Kiểm chứng", "Thước đo"], ["**TN1** Nhận dạng học tiếp", "Tầng 2, nhãn đến trễ một tuần", "macro-F1 trên tuần kế tiếp"], ["**TN2** Bốn môi trường", "Tầng 3: học mới, nhớ cũ", "F1 so với thói quen thật"], ["**TN3** Dữ liệu thật", "Tầng 3 trên ba nhà", "F1 dự báo ngày kế tiếp (± 30 phút)"], ["**TN4** Từ cảm biến tới thói quen", "Cả ba tầng", "F1 dự báo ngày kế tiếp"]], 30, 136, 660, (2, 2, 2.2), rowh=33, size=11.5)
s.text("Tham số của **mọi** phương pháp chọn trên nửa đầu dữ liệu; nửa sau chỉ để báo cáo", 60, 318, 600, 30, 12)

s = slide(4, "TN1: vì sao không chấm với nhãn tức thời", f"""Trước tiên em kiểm tra cách chấm quen thuộc của học trực tuyến: đoán một sự kiện, biết ngay nhãn đúng rồi học. Dòng đầu là một bộ không học gì, chỉ lặp lại nhãn đúng vừa rồi. Nó đạt {T['nc_lo']} đến {T['nc_hi']}, cao hơn cả ARF. Vậy điểm cao ở đây chủ yếu do nhãn lặp lại, không phải do nhận dạng giỏi. Khi nhãn chỉ đến cuối tuần như thực tế, ARF giảm còn {T['ad_lo']} đến {T['ad_hi']}. Vì thế các thí nghiệm sau đều dùng nhãn đến trễ. Lưu ý: đây là ARF gốc, em không cài lại bộ phát hiện LED của Chen.""")
s.table(md("T_NOCHANGE"), 40, 100, 640, (2.6, 1.3, 1, 1, 1), rowh=36, size=12, hl=(1,))
s.text("macro-F1, trung bình các tuần", 40, 248, 640, 18, 11, bold=True)
s.bullets(["Hai sự kiện liền nhau thường **cùng nhãn**, nên lặp lại nhãn vừa rồi đã đạt điểm rất cao [Zlio2015].", "Trong nhà thật, nhãn **không đến ngay** → từ đây, mọi phương pháp chỉ nhận nhãn **cuối tuần**."], 50, 282, 620, 80)

rt = md("T_REC")
s = slide(4, "TN1: nhận dạng học tiếp theo tuần", T["N_REC"])
s.pic(ROOT / "figures/rec.png", 14, 72, box=(692, 178), alt="Macro-F1 theo tuần của các cách học"); s.table(rt, 60, 254, 600, (2.4, 1, 1, 1, 1.1), rowh=20.5, size=10.5, hl=(5,))

s = slide(4, "TN2: bốn môi trường", """Dữ liệu thật không cho biết thói quen đổi vào ngày nào, nên để đo đúng khả năng học mới và nhớ cũ, em mô phỏng bốn môi trường, mỗi môi trường 21 ngày. Môi trường 1 là nếp ban đầu. Môi trường 2, R2 đổi giờ thuốc và thêm việc mới. Môi trường 3, R1 đi vắng. Môi trường 4, trở lại đúng nếp ban đầu. Mỗi việc chỉ xảy ra 85 phần trăm số ngày và có thêm nhiễu, lặp lại với 20 hạt giống.""")
s.table([["Thói quen", "MT1\nngày 1-21", "MT2\nngày 22-42", "MT3\nngày 43-63", "MT4\nngày 64-84"], ["R1: thức dậy, làm việc, đi ngủ", "x", "x", "", "x"], ["R2: thức dậy, đi ngủ", "x", "x", "x", "x"], ["R2: uống thuốc", "7:15", "**9:00**", "**9:00**", "7:15"], ["R2: tập thể dục 16:00", "", "x", "x", ""], ["Chung: ăn sáng, ăn tối", "x", "x", "x", "x"], ["**Kiểm tra**", "Học từ đầu", "**Học mới**", "**Bỏ cái đã ngừng**", "**Nhớ lại**"]], 30, 84, 660, (2.2, 1, 1, 1.2, 1), rowh=34, size=11.5)
s.text("Xác suất làm mỗi ngày 0,85; giờ lệch chuẩn 12 phút; thêm nhiễu 0,3; lặp 20 hạt giống", 40, 340, 640, 24, 11)

s = slide(4, "TN2: F1 theo ngày", """Đường xanh đậm là PHCL. Học một lần, đường xám, sai khi nếp đổi. Quét toàn bộ lịch sử, đường tím, nhận ra rất chậm vì ngày mới phải cân với cả quá khứ. Quét cửa sổ 14 ngày, đường xanh lá, tốt khi ổn định, nhưng ở môi trường 4 phải mất năm ngày mới bắt đầu nhận lại vì đã quên hẳn nếp của R1. PHCL giữ nút ở trạng thái ngủ nên hồi phục ngay từ ngày thứ hai.""")
s.pic(ROOT / "figures/env.png", 60, 72, box=(600, 306), alt="F1 theo ngày qua bốn môi trường")

s = slide(4, "TN2: so sánh", """Về con số, PHCL có F1 trung bình cao nhất, 0,938. Chênh lệch với học một lần và hai cách quét là rõ ràng. Với kiểu CASAS/PAM thì chênh lệch nhỏ, 0,934 so với 0,938, chỉ ở ranh giới ý nghĩa thống kê; CASAS/PAM nhận cái mới nhanh hơn, còn PHCL bỏ cái cũ và nhớ lại nhanh hơn. Bỏ từng thành phần thì hai độ mạnh quan trọng nhất, rồi đến gộp nút, rồi đến trạng thái ngủ. Trạng thái ngủ có lợi đúng ở môi trường 4: 0,937 so với 0,893.""")
a, b = md("T_ENV"), md("T_ENVABL"); a[0] = b[0] = ["", "F1 trung bình", "Sau MT2", "Sau MT3", "Sau MT4"]
s.table(a, 30, 80, 660, (2.2, 1.5, 1, 1, 1), rowh=24, size=11, hl=(5,)); s.text("Số ngày để F1 trở lại ≥ 0,9 sau mỗi lần đổi (21: không đạt)", 30, 225, 660, 16, 10)
s.text("Bỏ từng thành phần của PHCL", 30, 246, 660, 16, 11, bold=True); s.table(b, 30, 264, 660, (2.2, 1.5, 1, 1, 1), rowh=21, size=10.5, hl=(1,))

s = slide(4, "TN3: thói quen trên dữ liệu thật", """Tính trung bình ba nhà thật, PHCL cao nhất, 0,393, so với học một lần là 0,274. Xét từng nhà thì không phải lúc nào cũng vậy: quét toàn bộ lịch sử tốt nhất ở Cairo, quét cửa sổ 14 ngày tốt nhất ở Tulum1. So với kiểu CASAS/PAM, hai phương pháp gần nhau, 0,393 và 0,380: PHCL ít báo thừa hơn, CASAS/PAM bắt được nhiều hơn. Con số F1 nhìn thấp vì có nhiều việc người ta làm không theo giờ nào cả, nên dùng để so sánh chứ không phải độ chính xác tuyệt đối.""")
s.pic(ROOT / "figures/real.png", 20, 74, box=(420, 270), alt="F1 dự báo ngày kế tiếp trên ba nhà"); g = pd.read_csv(RES / "real.csv"); g = g[g.source == "nhãn thật"].groupby("method")[["P", "R", "F1"]].mean()
s.table([["Trung bình 3 nhà", "P", "R", "F1"]] + [[m, n(g.P[m], 2), n(g.R[m], 2), n(g.F1[m])] for m in ("Học một lần", "Quét toàn bộ lịch sử", "Quét cửa sổ gần nhất", "Kiểu CASAS/PAM", "PHCL")], 448, 92, 256, (2.3, .8, .8, 1), rowh=25, size=10.5, hl=(5,))
s.bullets(["**Tính trung bình**, PHCL cao nhất; quét toàn bộ tốt nhất ở Cairo, quét cửa sổ ở Tulum1.", "So với CASAS/PAM: **gần nhau về F1**; PHCL ít báo thừa hơn."], 446, 256, 258, 100, size=11.5)

s = slide(4, "TN3: bộ nhớ đọc được", """Đây là các nút của R2 ở Cairo qua 56 ngày. Ô vuông là nút đang hoạt động, dấu chéo là đang ngủ. Thức dậy khoảng 6 giờ 45 và uống thuốc khoảng 7 giờ 05 được giữ thành hai nút riêng dù cách nhau chỉ 20 phút. Từ khoảng ngày 35, R2 có mấy buổi sáng muộn, bộ nhớ tạo thêm nút 9 giờ rồi cho ngủ khi không còn nữa. Đi ngủ cũng dời dần từ khoảng 20 giờ 10 sang 21 giờ. Người không chuyên vẫn đọc được.""")
s.pic(ROOT / "figures/timeline.png", 14, 74, box=(440, 296), alt="Các nút thói quen của R2 theo ngày")
fr = [r for r in T["_final"] if r[0] == "R2"]
s.text("Bộ nhớ ở ngày cuối nói gì về R2?", 468, 92, 236, 18, 12, bold=True)
for i, r in enumerate(fr): s.box(474, 118 + i * 42, 224, 34, f"{r[1]} khoảng **{r[2]}**", fill="FCE5CD", size=12)
s.bullets(["Uống thuốc **tách riêng** khỏi thức dậy, dù chỉ cách khoảng 20 phút.", "Giờ dời thì **thêm nút mới**, nút cũ đi ngủ."], 466, 130 + 42 * len(fr), 236, 110, size=11.5)

s = slide(4, "TN4: từ cảm biến tới thói quen", T["N_E2E"])
s.table(md("T_E2E"), 40, 84, 640, (2.5, 1, 1, 1, 1.1), rowh=27, size=11.5, hl=(5,)); s.text("F1 dự báo ngày kế tiếp khi bộ nhớ nhận đầu vào từ các cách nhận dạng khác nhau", 40, 276, 640, 18, 10.5, bold=True)
s.bullets(json.loads(T["B_E2E"]), 50, 300, 620, 72, size=11.5, gap=4)

s = slide(4, "Chi phí học tiếp", T["N_COST"])
w = pd.read_csv(RES / "cost_rec.csv").set_index("home"); c2 = pd.read_csv(RES / "cost.csv").set_index("home"); z = "tulum2"
tc = md("T_COST"); s.table([tc[0]] + tc[1:], 30, 82, 660, (3.6, 1, 1, 1), rowh=24.5, size=11, hl=(1, 3, 5, 7))
s.text(f"Tulum2 (137 ngày): tầng 2 nhanh hơn {{o|{w.retrain_s[z] / w.phcl_s[z]:.0f} lần}}, giữ ít hơn {{b|{w.retrain_kept[z] / w.phcl_kept[z]:.0f} lần}} dữ liệu so với huấn luyện lại", 30, 318, 660, 34, 13, bold=True)

# ------------------------------------------------------------------ Kết luận
s = S(*SEC[5], None, T["N_CONC"])
s.bullets(json.loads(T["B_CONC"]), 37, 80, 647, 270, size=13.5, gap=11)
s = slide(5, "Hạn chế và hướng phát triển", """Em cũng nêu rõ các hạn chế. Nhận dạng vẫn là nút thắt. Tầng 2 vẫn cần nhãn hằng tuần. Lợi thế học mới, nhớ cũ mới được thấy rõ trên dữ liệu mô phỏng, trên dữ liệu thật thì gần với CASAS/PAM. Nhãn gắn người còn ít. Từ đó có các hướng tiếp theo: chỉ hỏi nhãn ở những đoạn các chuyên gia bất đồng; dùng thói quen đã học để hỗ trợ ngược lại nhận dạng; tách ngày thường, cuối tuần; và thử trên dữ liệu dài hơn, nhà đông người hơn.""")
s.group(30, 100, 320, 252, "Hạn chế"); s.group(370, 100, 320, 252, "Hướng phát triển")
s.bullets(["**Nhận dạng** vẫn là nút thắt của toàn hệ thống.", "Tầng 2 vẫn cần **nhãn hằng tuần**.", "Lợi thế nhớ lại thấy rõ trên mô phỏng; trên dữ liệu thật **gần với CASAS/PAM**.", "Nhãn gắn người còn ít, nhất là ở Tulum2."], 40, 114, 300, 230, size=12.5, gap=10)
s.bullets(["Chỉ hỏi nhãn ở đoạn **các chuyên gia bất đồng**.", "Dùng **thói quen đã học** làm thông tin cho nhận dạng.", "Tách **ngày thường và cuối tuần**, thói quen nối chuỗi.", "Dữ liệu dài hơn, nhà **từ ba người**."], 380, 114, 300, 230, size=12.5, gap=10)

s = S(None, "Tham chiếu", None, "Danh sách các tài liệu được nhắc tới trong slide.")
R_ = ["[Gros1988] S. Grossberg. Nonlinear neural networks: Principles, mechanisms, and architectures. Neural Networks, 1(1):17-61, 1988.",
      "[Kuhn1955] H. W. Kuhn. The Hungarian method for the assignment problem. Naval Research Logistics Quarterly, 2:83-97, 1955.",
      "[Rash2009] P. Rashidi, D. J. Cook. Keeping the resident in the loop: Adapting the smart home to the user. IEEE Trans. SMC - Part A, 39(5):949-959, 2009.",
      "[Elwe2011] R. Elwell, R. Polikar. Incremental learning of concept drift in nonstationary environments. IEEE Trans. Neural Networks, 22(10):1517-1531, 2011.",
      "[Hamk2001] F. H. Hamker. Life-long learning cell structures. Neural Networks, 14(4-5):551-573, 2001.",
      "[Cook2013] D. J. Cook, A. S. Crandall, B. L. Thomas, N. C. Krishnan. CASAS: A smart home in a box. Computer, 46(7):62-69, 2013.",
      "[Zlio2015] I. Žliobaitė et al. Evaluation methods and decision theory for classification of streaming data with temporal dependence. Machine Learning, 98(3):455-482, 2015.",
      "[Gome2017] H. M. Gomes et al. Adaptive random forests for evolving data stream classification. Machine Learning, 106:1469-1495, 2017.",
      "[Chen2021] D. Chen. Sensor-based human activity recognition in a multi-resident smart home environment. PhD thesis, Auckland University of Technology, 2021."]
s.bullets(R_, 37, 70, 647, 300, size=9.5, gap=6)
s = S(notes="Em xin cảm ơn thầy cô đã lắng nghe. Em rất mong nhận được góp ý của thầy cô.", layout="BLANK")
s.text("Cảm ơn thầy cô đã lắng nghe!", 40, 170, 640, 60, 28, bold=True, italic=True)

finish(sys.argv[1])
