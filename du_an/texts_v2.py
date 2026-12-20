"""Các đoạn nhận xét kết quả. Con số lấy từ results_v2/; nhận định phải được đối chiếu lại khi chạy lại thí nghiệm."""
import json

import pandas as pd

from numbers_v2 import HM, R, ROOT, n, rec_table


def build():
    _, p = rec_table()
    q = pd.read_csv(R / "real.csv"); e = q[q.method == "PHCL"].pivot(index="source", columns="home", values="F1")[HM]; e["mean"] = e.mean(axis=1)
    av = lambda m: q[(q.method == m) & (q.source == "rifk")].F1.mean()
    w, c = pd.read_csv(R / "cost_rec.csv").set_index("home"), pd.read_csv(R / "cost.csv").set_index("home")
    r = lambda m, h="mean": n(p.loc[m, h])
    f = lambda m, h="mean": n(e.loc[m, h])
    up = "nhãn thật"
    sp = [w.retrain_s[h] / w.phcl_s[h] for h in HM]; kp = [w.retrain_kept[h] / w.phcl_kept[h] for h in HM]; s3 = [c.scan_ms[h] / c.mem_ms[h] for h in HM]
    rng = lambda v: f"{min(v):.0f} đến {max(v):.0f}"
    t = {}
    t["P_REC"] = f"""Kết quả cho thấy ba điều.

*Học tiếp là cần thiết.* Mô hình học một lần chỉ đạt {r('static')} tính trung bình, thấp hơn PHCL ({r('rifk')}) ở cả ba nhà. Hai tuần đầu không chứa đủ các hoạt động và cách thực hiện sẽ gặp về sau.

*Chỉ học cái mới là chưa đủ.* Cách chỉ dùng tuần mới nhất đạt {r('last')}. Mỗi tuần thiếu một số hoạt động hiếm, nên mô hình của tuần đó không biết các hoạt động này khi chúng xuất hiện trở lại. Đây là biểu hiện của quên đột ngột đã nêu ở Chương 2.

*PHCL ngang với huấn luyện lại toàn bộ* ({r('rifk')} so với {r('retrain')}), trong khi mỗi tuần chỉ dùng dữ liệu mới và bộ đệm cố định. ARF với nhãn gộp và nhãn đến trễ chỉ đạt {r('arf_delay')}: nhãn gộp tạo ra nhiều lớp rất ít mẫu, và cây Hoeffding cần nhiều mẫu mới tách nút.

Dù vậy, macro-F1 của mọi phương pháp còn thấp. Các hoạt động hiếm kéo trung bình xuống nhiều; Phụ lục B cho F1 của từng hoạt động ở Cairo."""
    t["P_RECABL"] = f"""Bỏ *bộ đệm phát lại* làm F1 trung bình giảm nhẹ, từ {r('rifk')} xuống {r('rifk-replay')}. Bộ đệm có ích ở Cairo và Tulum1, còn ở Tulum2 thì không: nhà này có trung bình khoảng 95 lần thực hiện mỗi ngày, nên một tuần mới đã đủ mẫu cho phần lớn hoạt động. *Trọng số riêng cho từng hoạt động* thì gần như không tạo khác biệt về trung bình ({r('rifk')} so với {r('rifk-class')} khi dùng một trọng số chung). Có thể giải thích điều này từ thiết kế: cả hai phiên bản đều đã loại chuyên gia chưa từng học hoạt động ra khỏi phép kết hợp, và nhờ bộ đệm phát lại, hầu hết chuyên gia đều biết hầu hết hoạt động, nên các trọng số không còn khác nhau nhiều. Vì vậy dự án không coi trọng số theo hoạt động là nguồn cải thiện độ chính xác; phần đóng góp thực nghiệm của tầng 2 chủ yếu nằm ở cách học theo khối với trạng thái có giới hạn."""
    t["P_E2E"] = f"""So với nhãn thật ({f(up)}), dùng lần thực hiện do tầng 2 dự đoán làm F1 của thói quen còn {f('rifk')}. Phần chênh này là cái giá của lỗi nhận dạng.

Nhận dạng tốt hơn chưa chắc cho thói quen tốt hơn. Ở Cairo, mô hình học một lần có macro-F1 thấp nhất trong các cách dùng rừng ngẫu nhiên nhưng cho F1 thói quen {f('static', 'cairo')}, cao hơn PHCL ({f('rifk', 'cairo')}). Một nguyên nhân thấy được là lần thực hiện bị *cắt vụn*: PHCL báo khoảng 31 lần mỗi ngày, huấn luyện lại toàn bộ khoảng 29 và học một lần khoảng 17, trong khi nhãn thật chỉ có khoảng 11. Mỗi mảnh vụn lặp lại vào giờ gần giống nhau có thể trở thành một nút thói quen thừa, làm precision giảm. macro-F1 theo sự kiện không phạt lỗi này.

Bộ nhớ của PHCL cũng nhạy với loại nhiễu này hơn cách quét. Với cùng đầu vào do tầng 2 của PHCL dự đoán, quét cửa sổ 14 ngày đạt trung bình {n(av('Quét cửa sổ gần nhất'))}, cao hơn bộ nhớ ({f('rifk')}); kiểu CASAS/PAM đạt {n(av('Kiểu CASAS/PAM'))} và quét toàn bộ lịch sử đạt {n(av('Quét toàn bộ lịch sử'))}. Quét cửa sổ hơn ở Cairo và Tulum1, còn PHCL hơn ở Tulum2. Như vậy, ưu thế về F1 của bộ nhớ khi dùng nhãn thật chưa giữ được khi đầu vào nhiễu. Tương tự, bản tầng 2 không có bộ đệm báo ít mảnh vụn hơn nên cho F1 thói quen cao hơn ({f('rifk-replay')}), dù macro-F1 thấp hơn.

Từ đó có một yêu cầu cho bước tiếp theo: tầng 2 cần được tối ưu theo *lần thực hiện* chứ không chỉ theo từng sự kiện, và bước giải mã cần nối các mảnh vụn trước khi chuyển sang tầng 3."""
    t["P_COST"] = f"""Ở tầng 2, học thêm một tuần bằng PHCL nhanh hơn huấn luyện lại từ {rng(sp)} lần và giữ ít dữ liệu hơn từ {rng(kp)} lần. Quan trọng hơn là xu hướng: chi phí huấn luyện lại tăng theo số ngày đã thu thập, còn chi phí của PHCL bị chặn bởi cỡ một tuần dữ liệu cộng bộ đệm. Ở tầng 3, một bước cập nhật mất chưa tới một mili giây, nhanh hơn quét toàn bộ lịch sử từ {rng(s3)} lần; số nút phụ thuộc vào số thói quen chứ không vào số ngày.

Bộ đệm của PHCL vẫn chứa một lượng nhỏ mẫu cũ, ở dạng vector đặc trưng đã gán nhãn. Do đó PHCL giảm chứ không loại bỏ hoàn toàn việc lưu dữ liệu sinh hoạt."""
    t["T_REQ"] = f"""| Yêu cầu | Mức đáp ứng | Căn cứ |
|:-----|:---|:----------|
| Y1 Theo từng cư dân | Một phần | Tách được thói quen của R1 và R2 ở Cairo, nhưng chỉ với hoạt động có nhãn ghi người |
| Y2 Không đọc lại lịch sử | Đạt | Mỗi tuần giữ ít dữ liệu hơn huấn luyện lại từ {rng(kp)} lần, F1 tương đương |
| Y3 Nhãn đến trễ | Đạt | Mọi kết quả của PHCL đều dùng nhãn đến cuối tuần |
| Y4 Ổn định và mềm dẻo | Đạt trên mô phỏng | Trên 0,92 ở cả ba lần đổi nếp; trên dữ liệu thật, chênh lệch với CASAS/PAM nhỏ |
| Y5 Đọc được | Đạt | Mỗi nút sinh ra một câu, [[tbl:final]] |"""
    t["P_CONC"] = f"""Với nhãn đến trễ một tuần, tầng nhận dạng của PHCL đạt macro-F1 {r('rifk')}, ngang với huấn luyện lại toàn bộ ({r('retrain')}) nhưng học nhanh hơn từ {rng(sp)} lần. Trên dữ liệu mô phỏng bốn môi trường, bộ nhớ thói quen đạt F1 0,938, cao hơn rõ rệt so với học một lần và các cách quét, và nhỉnh hơn cơ chế của CASAS/PAM (0,934). Trên ba nhà thật, PHCL có F1 trung bình cao nhất trong các phương pháp được so sánh ({f(up)}), nhưng chưa đủ dữ liệu để khẳng định hơn CASAS/PAM. Khi nối cả ba tầng, F1 còn {f('rifk')}, thấp hơn một chút so với quét cửa sổ trên cùng đầu vào ({n(av('Quét cửa sổ gần nhất'))}), cho thấy nhận dạng là phần cần cải thiện trước tiên."""
    t["ABS_VN"] = f"""Với nhãn chỉ đến vào cuối mỗi tuần, tầng nhận dạng đạt macro-F1 {r('rifk')}, ngang với huấn luyện lại toàn bộ ({r('retrain')}) trong khi học nhanh hơn từ {rng(sp)} lần. Bộ nhớ thói quen đạt F1 0,938 trên dữ liệu mô phỏng, so với 0,919 của cách quét cửa sổ gần nhất và 0,934 của cơ chế CASAS. Trên dữ liệu thật, PHCL có F1 trung bình cao nhất trong các phương pháp được so sánh ({f(up)}) nhưng chênh lệch với cơ chế CASAS còn nhỏ; khi nối từ cảm biến tới thói quen, lỗi nhận dạng là nút thắt chính."""
    d = lambda s: s.replace(",", ".")
    t["ABS_EN"] = f"""With labels arriving only at the end of each week, the recognition tier reaches a macro-F1 of {d(r('rifk'))}, on par with full retraining ({d(r('retrain'))}), while each update is {rng(sp).replace('đến', 'to')} times faster. The habit memory achieves an F1 of 0.938 on the simulated stream, compared with 0.919 for a sliding-window rescan and 0.934 for the CASAS mechanism. On real data, PHCL has the highest average F1 among the compared methods ({d(f(up))}), although its margin over the CASAS mechanism is small. In the full pipeline from sensors to habits, recognition errors remain the main bottleneck."""
    t["N_REC"] = f"""Mỗi điểm trên hình được chấm trên tuần mà mô hình chưa thấy. Học một lần thấp nhất trong các cách dùng rừng, trung bình {r('static')}. Chỉ học tuần mới nhất thì quên hoạt động hiếm. PHCL đạt {r('rifk')}, ngang với huấn luyện lại toàn bộ là {r('retrain')}, nhưng không phải giữ lại toàn bộ dữ liệu. Em cũng thử bỏ từng thành phần: bộ đệm phát lại có ích ở hai trong ba nhà, còn trọng số theo từng hoạt động thì gần như không đổi kết quả trung bình."""
    t["N_E2E"] = f"""Đây là kết quả khi nối cả ba tầng. Dùng nhãn thật thì F1 là {f(up)}, dùng nhận dạng của PHCL thì còn {f('rifk')}. Em muốn nói rõ một điểm: ở Cairo, nhận dạng tốt hơn lại không cho thói quen tốt hơn, vì các lần thực hiện bị cắt vụn, khoảng 31 lần một ngày so với 11 lần thật. Với đầu vào nhiễu như vậy, quét cửa sổ 14 ngày đạt {n(av('Quét cửa sổ gần nhất'))}, nhỉnh hơn bộ nhớ của em. Vì thế, sửa tầng nhận dạng là việc cần làm đầu tiên."""
    t["B_E2E"] = json.dumps([f"Lỗi nhận dạng làm F1 giảm từ **{f(up)}** xuống **{f('rifk')}**.", "Ở Cairo, lần thực hiện bị **cắt vụn**: khoảng 31 lần/ngày, thật chỉ 11 → sinh nút thừa.", f"Với đầu vào nhiễu, quét cửa sổ đạt **{n(av('Quét cửa sổ gần nhất'))}**, nhỉnh hơn bộ nhớ → cần tối ưu nhận dạng theo **lần thực hiện**."], ensure_ascii=False)
    t["N_COST"] = f"""Về chi phí, mỗi tuần PHCL học nhanh hơn huấn luyện lại từ {rng(sp)} lần. Quan trọng hơn, chi phí huấn luyện lại tăng dần theo thời gian, còn của PHCL bị chặn. Tầng bộ nhớ mất chưa tới một mili giây mỗi ngày."""
    t["B_CONC"] = json.dumps(["Phân tích các kỹ thuật nền và chỉ ra điểm cần hiệu chỉnh: **nhãn tức thời**, **một trọng số chung**, **quên bằng cách xóa**.", "Đề xuất kiến trúc **PHCL**: ba tầng, hai vòng học tiếp (tuần, ngày).", f"Nhận dạng học tiếp **ngang huấn luyện lại toàn bộ** ({r('rifk')} so với {r('retrain')}), nhanh hơn **{rng(sp)} lần**.", "Bộ nhớ thói quen đạt F1 **0,938** qua bốn môi trường; nhớ lại nếp cũ nhờ **trạng thái ngủ**.", f"Trên dữ liệu thật: F1 trung bình **{f(up)}**, cao nhất trong các cách so sánh, nhưng **sát với CASAS/PAM**."], ensure_ascii=False)
    t["N_CONC"] = """Tóm lại, dự án phân tích các kỹ thuật đã có, chỉ ra điểm cần sửa và đề xuất kiến trúc PHCL. Phần nhận dạng học tiếp ngang với huấn luyện lại mà rẻ hơn nhiều. Phần bộ nhớ thói quen vừa học mới vừa nhớ cũ, thấy rõ trên dữ liệu mô phỏng. Trên dữ liệu thật, kết quả trung bình tốt nhất nhưng còn sát với CASAS/PAM, nên em chưa khẳng định là hơn."""
    return t


if __name__ == "__main__":
    (ROOT / "du_an/texts_v2.json").write_text(json.dumps(build(), ensure_ascii=False, indent=1), encoding="utf-8")
