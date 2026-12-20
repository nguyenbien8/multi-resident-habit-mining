# PHCL: học liên tục thói quen của từng cư dân trong nhà thông minh nhiều người

| | |
|---|---|
| **Đề tài** | Nghiên cứu phương pháp học liên tục thói quen sinh hoạt của từng cư dân trong nhà thông minh nhiều người |
| **Loại** | Dự án khoa học, hướng tới khóa luận tốt nghiệp ngành Khoa học máy tính, UET-VNU |
| **Sinh viên** | Nguyễn Văn Biển |
| **Giảng viên hướng dẫn** | TS. Vũ Thị Hồng Nhạn |

Cảm biến chuyển động chỉ biết có người đi qua, không biết đó là ai, và nếp sống thì thay đổi theo thời gian.
**PHCL** (Per-resident Habit Continual Learning) là kiến trúc học thói quen của từng người, học tiếp từ dữ liệu
mới mà không đọc lại toàn bộ lịch sử.

| Tầng | Nhiệm vụ | Học tiếp |
|---|---|---|
| 1. Biểu diễn | Đồ thị cảm biến học từ dữ liệu, vector đặc trưng cửa sổ 20 sự kiện | Dựng một lần từ 14 ngày đầu |
| 2. Nhận dạng | Cặp (cư dân, hoạt động), tập chuyên gia có trọng số theo từng hoạt động, bộ đệm cố định | Mỗi tuần |
| 3. Bộ nhớ thói quen | Mỗi nút là một thói quen: giờ, độ mạnh dài hạn và ngắn hạn, trạng thái ứng viên / hoạt động / ngủ | Mỗi ngày |

## Kết quả chính

Đánh giá trên ba nhà CASAS có hai cư dân: Cairo, Tulum1, Tulum2.

| Thí nghiệm | PHCL | So sánh |
|---|---|---|
| TN1. Nhận dạng học tiếp theo tuần (macro-F1 trung bình) | **0,445** | Học lại toàn bộ 0,436; học một lần 0,319 |
| TN1. Thời gian học tầng 2 | **4,9 đến 10,4 giây** | Học lại toàn bộ: 91,5 đến 389 giây (chậm hơn 19 đến 54 lần) |
| TN2. Học mới và nhớ cũ, môi trường mô phỏng (F1) | **0,938** | Kiểu CASAS/PAM 0,934; quét cửa sổ 0,919 |
| TN3. Thói quen từ nhãn thật (F1) | **0,393** | Kiểu CASAS/PAM 0,380; quét cửa sổ 0,357 |
| TN4. Từ cảm biến tới thói quen (F1) | 0,310 | Quét cửa sổ tốt hơn: **0,326** |

Hạn chế: khi đầu vào là nhãn do tầng 2 dự đoán (TN4), PHCL còn kém quét cửa sổ. Nhận dạng vẫn là nút thắt.

## Báo cáo và slide

- [`v2/slide_v2.html`](v2/slide_v2.html): slide, tải về và mở bằng trình duyệt.
- [`v2/bao_cao_v2_overleaf.zip`](v2/bao_cao_v2_overleaf.zip): báo cáo LaTeX, cách mở ở [`v2/README.md`](v2/README.md).

## Cài đặt

Python 3.10+. Trên Windows, nếu đường dẫn thư mục có dấu tiếng Việt, hãy tạo môi trường ảo ở đường dẫn ASCII.

```bash
python -m venv C:/Users/<tên>/.venvs/kltn
C:/Users/<tên>/.venvs/kltn/Scripts/python -m pip install -e ".[dev]" river python-docx
```

Dữ liệu: tải `new_labeled_data.zip` (CC BY 4.0) từ [Zenodo 17180309](https://zenodo.org/records/17180309),
đặt vào `data/raw/casas/`.

## Chạy lại

```bash
export PYTHONPATH=src PYTHONUTF8=1
python -m mrhabits.experiments_v2 rec cairo             # TN1 (lặp lại cho tulum1, tulum2)
python -m mrhabits.experiments_v2 arf cairo             # ARF, nhãn tức thời
python -m mrhabits.experiments_v2 delay cairo shuffle   # ARF, nhãn đến cuối tuần
python -m mrhabits.cost_rec                             # chi phí tầng 2 (chạy khi máy rảnh)
python -m mrhabits.experiments_habit                    # TN2, TN3, TN4, chi phí tầng 3
python -m mrhabits.response                             # phân tích đáp ứng của bộ nhớ
python du_an/texts_v2.py                                # nhận xét kèm số liệu
python du_an/figures.py                                 # hình cho slide
python du_an/figures.py bao_cao                         # hình cho báo cáo
python du_an/build_slides.py v2                         # slide HTML
python du_an/build_latex.py v2/tex                      # gói Overleaf
python -m pytest
```

## Cấu trúc

```text
v2/            bản bàn giao hiện tại: slide HTML và gói Overleaf của báo cáo
v1/            bản bàn giao đợt 1 (khóa luận Overleaf, slide)
src/mrhabits/  mã nguồn; phần của PHCL: topology, recognition, incremental, memory, habit_stream
du_an/         nội dung báo cáo (markdown), slide, hình và mã dựng
results_v2/    kết quả thực nghiệm của PHCL (CSV, JSON)
results/, thesis/, slides/   kết quả và mã nguồn của bản v1
tests/         kiểm thử
```

## Tài liệu nền

- D. Chen. *Sensor-based Human Activity Recognition in a Multi-resident Smart Home Environment.* Luận án tiến sĩ, AUT, 2021.
- P. Rashidi, D. J. Cook. *Keeping the Resident in the Loop: Adapting the Smart Home to the User.* IEEE Trans. SMC-A, 2009.
- R. Elwell, R. Polikar. *Incremental Learning of Concept Drift in Nonstationary Environments.* IEEE Trans. Neural Networks, 2011.
- D. J. Cook và cộng sự. *CASAS: A Smart Home in a Box.* IEEE Computer, 2013.
