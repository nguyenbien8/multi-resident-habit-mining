# PHCL: Per-resident Habit Continual Learning

Học liên tục thói quen sinh hoạt của từng cư dân trong nhà thông minh nhiều người, chỉ từ cảm biến môi trường.

![Python](https://img.shields.io/badge/python-3.10%2B-3776AB) ![Dataset](https://img.shields.io/badge/dataset-CASAS-1B8F5A)

> **English.** PHCL learns the daily habits of each resident in a multi-resident smart home from ambient sensors only.
> It updates its activity recogniser weekly and its habit memory daily, without re-reading the full history.

## Bài toán

Cảm biến chuyển động chỉ biết có người đi qua, không biết đó là ai. Khi hai người ở chung, sự kiện của họ trộn vào nhau.
Nếp sống cũng thay đổi theo thời gian, nên mô hình học một lần sẽ dần lạc hậu, còn học lại từ đầu mỗi tuần thì tốn kém.

PHCL nhận dòng sự kiện trộn và trả về, sau mỗi ngày, danh sách thói quen hiện tại: *ai*, *làm gì*, *vào khoảng mấy giờ*.

## Kiến trúc

![Kiến trúc PHCL](docs/images/architecture.png)

| Tầng | Nhiệm vụ | Cập nhật | Mã nguồn |
|---|---|---|---|
| 1. Biểu diễn | Học đồ thị cảm biến từ dữ liệu, tạo vector đặc trưng cho cửa sổ 20 sự kiện | Một lần, từ 14 ngày đầu | [`topology.py`](src/mrhabits/topology.py), [`recognition.py`](src/mrhabits/recognition.py) |
| 2. Nhận dạng | Nhận ra cặp (cư dân, hoạt động) bằng tập chuyên gia có trọng số riêng cho từng hoạt động, kèm bộ đệm cố định | Mỗi tuần | [`incremental.py`](src/mrhabits/incremental.py) |
| 3. Bộ nhớ thói quen | Lưu mỗi thói quen thành một nút có giờ, độ mạnh dài hạn và ngắn hạn | Mỗi ngày | [`memory.py`](src/mrhabits/memory.py) |

Thói quen bị ngưng không bị xóa ngay mà chuyển sang trạng thái *ngủ*. Khi quay lại, nó được nhớ ra thay vì phải học từ đầu.

![Vòng đời của một thói quen](docs/images/habit_states.png)

## Kết quả

Đánh giá trên ba nhà có hai cư dân của CASAS (Cairo, Tulum1, Tulum2), theo nguyên tắc dự đoán trước, học sau.

**Nhận dạng học tiếp theo tuần** (macro-F1):

| Phương pháp | Cairo | Tulum1 | Tulum2 | Trung bình |
|---|---|---|---|---|
| Học một lần | 0,305 | 0,302 | 0,351 | 0,319 |
| Chỉ học tuần mới nhất | 0,344 | 0,418 | 0,423 | 0,395 |
| Huấn luyện lại toàn bộ | 0,390 | 0,466 | 0,453 | 0,436 |
| **PHCL** | **0,401** | **0,478** | **0,457** | **0,445** |

![macro-F1 theo tuần](docs/images/weekly_f1.png)

**Thời gian học thêm một tuần dữ liệu** (giây):

| Phương pháp | Cairo | Tulum1 | Tulum2 |
|---|---|---|---|
| Huấn luyện lại toàn bộ | 198,1 | 91,5 | 389,0 |
| **PHCL** | **10,4** | **4,9** | **7,2** |

**Học thói quen** (F1):

| Thí nghiệm | PHCL | Kiểu CASAS/PAM | Quét cửa sổ gần nhất |
|---|---|---|---|
| Môi trường mô phỏng có thói quen mới, mất và quay lại | **0,938** | 0,934 | 0,919 |
| Dự báo ngày kế tiếp, từ nhãn thật | **0,393** | 0,380 | 0,357 |

**Hạn chế.** Khi chạy trọn đường từ cảm biến tới thói quen, PHCL đạt F1 0,310, thấp hơn quét cửa sổ (0,326) trên cùng
đầu vào. Nguyên nhân chính là lỗi lặp lại của tầng nhận dạng, đây cũng là hướng cải thiện tiếp theo.

## Cài đặt

Cần Python 3.10 trở lên.

```bash
git clone https://github.com/nguyenbien8/multi-resident-habit-mining.git
cd multi-resident-habit-mining
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev,arf]"
python -m pytest
```

Trên Windows, nên đặt môi trường ảo ở đường dẫn không có dấu tiếng Việt.

## Dùng thử bộ nhớ thói quen

Không cần tải dữ liệu:

```python
from mrhabits.memory import HabitMemory

memory = HabitMemory()
for _ in range(20):                                       # 20 ngày, uống thuốc lúc khoảng 7:15
    memory.update_day({("R2", "Take_Medicine"): [7.25]})

for resident, activity, hour, strength in memory.habits():
    print(resident, activity, hour, strength)             # R2 Take_Medicine 7.25 1.0
```

## Chạy lại thí nghiệm

Tải `new_labeled_data.zip` (CC BY 4.0) từ [Zenodo 17180309](https://zenodo.org/records/17180309) và đặt vào `data/raw/casas/`.

```bash
# Nhận dạng: chạy cho từng nhà
for home in cairo tulum1 tulum2; do
  python -m mrhabits.experiments_v2 rec $home             # PHCL và các phương pháp đối chứng
  python -m mrhabits.experiments_v2 arf $home             # ARF, nhãn đến ngay
  python -m mrhabits.experiments_v2 delay $home shuffle   # ARF, nhãn đến cuối tuần
done

python -m mrhabits.experiments_habit   # bộ nhớ thói quen, cần kết quả của bước trên
python -m mrhabits.cost_rec            # đo chi phí học
python -m mrhabits.response            # phân tích thời gian đáp ứng
```

Kết quả được ghi vào `results_v2/`.

## Cấu trúc

```text
src/mrhabits/   mã nguồn
tests/          kiểm thử
data/           nơi đặt dữ liệu tải về
results_v2/     kết quả của PHCL
results/        kết quả của các thí nghiệm học ngoại tuyến ban đầu (mrhabits.cli)
docs/images/    hình minh họa
```

## Tài liệu tham khảo

- D. Chen. *Sensor-based Human Activity Recognition in a Multi-resident Smart Home Environment.* Luận án tiến sĩ, AUT, 2021.
- P. Rashidi, D. J. Cook. *Keeping the Resident in the Loop: Adapting the Smart Home to the User.* IEEE Trans. SMC-A, 2009.
- R. Elwell, R. Polikar. *Incremental Learning of Concept Drift in Nonstationary Environments.* IEEE Trans. Neural Networks, 2011.
- D. J. Cook và cộng sự. *CASAS: A Smart Home in a Box.* IEEE Computer, 2013.

## Tác giả

Nguyễn Văn Biển, Trường Đại học Công nghệ, ĐHQGHN. Giảng viên hướng dẫn: TS. Vũ Thị Hồng Nhạn.
