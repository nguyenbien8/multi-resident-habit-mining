# Thực nghiệm và đánh giá

Chương này minh họa và kiểm chứng thiết kế ở Chương 3. Bốn thí nghiệm đi theo đúng các tầng của kiến trúc: TN1 cho tầng nhận dạng, TN2 và TN3 cho bộ nhớ thói quen, TN4 cho toàn bộ đường đi từ cảm biến tới thói quen.

## Lựa chọn dữ liệu

Hướng tiếp cận của dự án đặt ra yêu cầu rất cụ thể cho dữ liệu. [[tbl:crit]] nêu năm tiêu chí và lý do.

| Tiêu chí | Vì sao cần |
|:-------|:---------|
| C1. Hai người cùng ở | Bài toán là tách thói quen của từng người |
| C2. Chỉ dùng cảm biến môi trường gắn cố định | Đúng phạm vi: không camera, không thiết bị đeo |
| C3. Sinh hoạt tự nhiên, không theo kịch bản | Thói quen chỉ hình thành khi người ở sống bình thường |
| C4. Kéo dài nhiều tuần | Học tiếp theo tuần cần ít nhất vài lần cập nhật sau giai đoạn đầu |
| C5. Nhãn có thời điểm bắt đầu, kết thúc và ghi người thực hiện | Cần để huấn luyện tầng 2 và chấm thói quen theo người |

Table: Tiêu chí chọn dữ liệu, suy ra từ bài toán {#tbl:crit}

Bộ dữ liệu CASAS của Đại học Bang Washington [@cook2013casas; @casas2025zenodo] gồm các căn nhà thật có người ở, là bộ được dùng trong cả hai nghiên cứu nền của dự án [@chen2021thesis; @rashidi2009casas]. Trong bộ này, ba nhà hai người đáp ứng các tiêu chí trên là **Cairo**, **Tulum1** và **Tulum2**. [[tbl:data]] tóm tắt dữ liệu sau tiền xử lý.

{{T_DATA}}

Table: Ba nhà được dùng trong thực nghiệm, sau tiền xử lý {#tbl:data}

Ba nhà bổ sung cho nhau. *Cairo* có một nửa số lần thực hiện được ghi rõ người làm, gồm thức dậy và đi ngủ của cả hai người, làm việc của R1 và uống thuốc của R2, nên là nhà chính để xem xét thói quen theo từng người. *Tulum1* có nhịp sinh hoạt dày hơn, với các bữa ăn và bữa phụ gắn người. *Tulum2* dài nhất và có nhiều hoạt động song song nhất, thích hợp để kiểm tra khả năng học tiếp lâu dài; phần lớn nhãn của nhà này là hoạt động chung của hộ.

Bên cạnh dữ liệu thật, dự án dùng một *dòng dữ liệu mô phỏng bốn môi trường* (mục 4.5). Dữ liệu thật không cho biết chính xác thói quen thay đổi vào ngày nào, nên không đo trực tiếp được khả năng học mới và nhớ cũ; dữ liệu mô phỏng cho phép làm điều đó.

## Thu thập và tiền xử lý

**Cách dữ liệu được thu thập.** Cảm biến chuyển động hồng ngoại gắn trên trần hoặc tường, mỗi cái phủ một vùng nhỏ. Khi có người đi vào vùng phủ, cảm biến gửi trạng thái ON, khi hết chuyển động thì gửi OFF. Mỗi dòng nhật ký gồm thời điểm, mã cảm biến và trạng thái. Nhãn hoạt động được ghi thêm vào dòng bắt đầu và dòng kết thúc, ví dụ:

```
2009-06-10 06:19:50.009353  M024  ON   R2_Take_Medicine begin
2009-06-10 06:19:51.026231  M021  ON
...
2009-06-10 06:21:23.031714  M021  OFF  R2_Take_Medicine end
```

Đoạn trên trích từ ngày đầu tiên của nhà Cairo: R2 uống thuốc lúc 06:19 tại khu bếp (cảm biến M021, M024).

**Các bước tiền xử lý:**

1. *Phân tích cú pháp và sắp xếp* theo thời gian, vì một số sự kiện bị ghi lệch thứ tự tối đa 0,1 giây.
2. *Ghép cặp nhãn* bắt đầu – kết thúc thành các lần thực hiện. Tiền tố `R1_`, `R2_` trong tên nhãn cho biết người thực hiện; nhãn không có tiền tố được coi là hoạt động chung của hộ, ký hiệu $H$.
3. *Lọc ngày thiếu dữ liệu:* bỏ các ngày có số sự kiện dưới 20% trung vị của nhà đó.
4. *Chỉ giữ sự kiện chuyển động ON.* Sự kiện OFF lặp lại thông tin của ON, còn cảm biến nhiệt độ không chỉ ra vị trí của người.
5. *Gán nhãn cho từng sự kiện:* sự kiện nằm trong khoảng thời gian của lần thực hiện nào thì nhận nhãn đó; một sự kiện có thể có nhiều nhãn.
6. *Chia theo thời gian:* 14 ngày đầu để khởi tạo, phần còn lại chia thành các khối 7 ngày và đưa vào lần lượt.

[[fig:hours]] cho thấy giờ bắt đầu của các hoạt động có nhãn ở Cairo. Buổi sáng là lúc khó nhất: R1 thức dậy, R2 thức dậy, R2 uống thuốc và bữa sáng cùng rơi vào khoảng 6 giờ đến 9 giờ 30.

![Giờ bắt đầu của các lần thực hiện có nhãn ở nhà Cairo](figures/hours.png){#fig:hours width=14cm}

## Cài đặt và cách đánh giá

### Môi trường cài đặt

Hệ thống được viết bằng Python 3.11, dùng scikit-learn [@pedregosa2011sklearn] cho rừng ngẫu nhiên và river [@montiel2021river] cho ARF. Mọi thí nghiệm chạy trên CPU của một máy tính xách tay 12 luồng, không dùng GPU.

### Nguyên tắc đánh giá

Tất cả các phương pháp được chấm theo nguyên tắc *dự đoán trước, học sau* trên dữ liệu chưa thấy:

- **Tầng nhận dạng:** mô hình dự đoán cả tuần $b+1$, được chấm, rồi mới nhận nhãn của tuần đó để học. Thước đo là *macro-F1* trên từng sự kiện: F1 của mỗi hoạt động có mặt trong tuần, lấy trung bình cộng, để hoạt động hiếm có trọng lượng như hoạt động phổ biến.
- **Tầng thói quen, dữ liệu mô phỏng:** so tập thói quen $H_d$ với thói quen thật của ngày $d$. Một thói quen là đúng nếu cùng người, cùng hoạt động và lệch không quá 30 phút.
- **Tầng thói quen, dữ liệu thật:** không có danh sách thói quen thật, nên dự án đo bằng khả năng *dự báo ngày kế tiếp*: thói quen học được tới ngày $d$ được so với các lần thực hiện có nhãn của ngày $d+1$. Precision là tỉ lệ thói quen được dự báo mà ngày hôm sau xảy ra đúng giờ; recall là tỉ lệ lần thực hiện đã được dự báo.

F1 là trung bình điều hòa của precision và recall:

$$ F1=\frac{2\cdot P\cdot R}{P+R} . $$ {#eq:f1}

Cần lưu ý rằng F1 dự báo ngày kế tiếp có trần thấp hơn 1 nhiều, vì có những việc người ở làm không theo giờ nào cả. Con số này dùng để *so sánh* các phương pháp, không phải độ chính xác tuyệt đối.

### Phương pháp đối chứng

| Tầng | Đối chứng | Cách học |
|:--|:------|:---------|
| 2 | Học một lần | Rừng 150 cây trên 14 ngày đầu, sau đó giữ nguyên |
| 2 | Chỉ học tuần mới nhất | Bỏ mô hình cũ, học lại trên tuần vừa qua |
| 2 | Huấn luyện lại toàn bộ | Mỗi tuần học lại trên mọi dữ liệu đã có |
| 2 | ARF | Rừng thích nghi với bộ phát hiện trôi ADWIN, nhãn gộp, 10 cây |
| 3 | Học một lần | Quét cửa sổ trên giai đoạn đầu, sau đó giữ nguyên |
| 3 | Quét toàn bộ lịch sử | Mỗi ngày quét lại mọi ngày đã qua |
| 3 | Quét cửa sổ gần nhất | Mỗi ngày quét lại 14 ngày gần nhất |
| 3 | Kiểu CASAS/PAM | Một giá trị tiềm năng, tăng khi gặp lại, giảm dần, về 0 thì xóa |

Table: Các phương pháp đối chứng {#tbl:base}

ARF là mô hình nền mà LED-ARF của Chen phát triển lên. Dự án dùng bộ phát hiện trôi mặc định của ARF, không cài lại tập hợp LED, nên kết quả dưới đây là của ARF chứ không phải của LED-ARF. "Kiểu CASAS/PAM" là bản cài đặt lại cơ chế giá trị tiềm năng theo công thức [[eq:pam]], dùng chung cách ghép giờ và bước gộp nút với PHCL để sự khác nhau chỉ nằm ở cơ chế nhớ và quên.

### Chọn tham số

Tham số của *mọi* phương pháp ở tầng 3 được chọn bằng cùng một cách: tìm kiếm trên lưới, lấy bộ có F1 trung bình ba nhà cao nhất trên *nửa đầu* số ngày. Nửa sau chỉ dùng để báo cáo. Cùng bộ tham số đó được dùng cho dữ liệu mô phỏng.

| Phương pháp | Lưới tìm kiếm | Được chọn |
|:----|:---------|:------|
| PHCL, tầng 3 | $T_L\in\{10,14,21\}$, $T_S\in\{3,5\}$, $\eta_{\min}\in\{0{,}1;0{,}2\}$, $\varphi\in\{0{,}4;0{,}5\}$ | $T_L=21$, $T_S=5$, $\eta_{\min}=0{,}1$, $\varphi=0{,}4$ |
| Kiểu CASAS/PAM | $\alpha\in\{0{,}1;\dots;0{,}4\}$, $\varepsilon\in\{0{,}03;0{,}05;0{,}1\}$, ngưỡng $\in\{0{,}3;0{,}5;0{,}7\}$ | $\alpha=0{,}3$, $\varepsilon=0{,}03$, ngưỡng $0{,}7$ |
| Quét cửa sổ gần nhất | Cửa sổ $\in\{14,21,28\}$ ngày, ngưỡng $\in\{0{,}3;0{,}4;0{,}5\}$ | 14 ngày, ngưỡng $0{,}4$ |
| Quét toàn bộ lịch sử | Ngưỡng $\in\{0{,}3;0{,}4;0{,}5\}$ | Ngưỡng $0{,}4$ |

Table: Lưới tham số và giá trị được chọn trên nửa đầu dữ liệu {#tbl:param}

Các hằng số còn lại của PHCL (tuổi tối thiểu 5 ngày, ngưỡng ngủ 0,2, thời gian ngủ tối đa 60 ngày, số chuyên gia 5, cỡ bộ đệm) được đặt theo ý nghĩa thiết kế ở Chương 3 và không tinh chỉnh.

## TN1: Nhận dạng học tiếp theo tuần

### Vì sao không chấm với nhãn tức thời

Trước khi so sánh, cần kiểm tra cách chấm của các nghiên cứu học trực tuyến: dự đoán một sự kiện, nhận ngay nhãn đúng của nó rồi học. [[tbl:nochange]] thêm một bộ dự đoán *không học gì*, chỉ lặp lại nhãn đúng của sự kiện liền trước.

{{T_NOCHANGE}}

Table: macro-F1 theo hai cách cấp nhãn (trung bình các tuần) {#tbl:nochange}

Bộ dự đoán không học gì đạt {{nc_lo}}–{{nc_hi}}, cao hơn hẳn ARF được học với cùng loại nhãn. Lý do là hai sự kiện liên tiếp thường chỉ cách nhau vài giây và thuộc cùng một hoạt động. Như vậy, điểm số cao trong cách chấm này chủ yếu phản ánh sự lặp lại của nhãn, không phải năng lực nhận dạng. Nhận định này trùng với cảnh báo của Žliobaitė và cộng sự [@zliobaite2015].

Khi nhãn chỉ đến vào cuối tuần, đúng với điều kiện sử dụng thật, điểm của ARF giảm mạnh xuống {{ad_lo}}–{{ad_hi}}, kể cả khi đã xáo trộn thứ tự mẫu trong tuần để cây không lệch về nhãn cuối. Các thí nghiệm còn lại đều dùng nhãn đến trễ một tuần (yêu cầu Y3).

### So sánh các cách học tiếp

{{T_REC}}

Table: Nhận dạng trên tuần kế tiếp với nhãn đến trễ: macro-F1 trung bình các tuần {#tbl:rec}

![Macro-F1 của tầng nhận dạng theo từng tuần; mỗi điểm được chấm trên tuần mô hình chưa thấy](figures/rec.png){#fig:rec width=16cm}

{{P_REC}}

### Vai trò của từng thành phần

{{T_RECABL}}

Table: Bỏ từng thành phần của tầng nhận dạng {#tbl:recabl}

{{P_RECABL}}

## TN2: Học mới và nhớ cũ trên bốn môi trường

### Thiết lập

Dòng dữ liệu gồm bốn môi trường nối tiếp, mỗi môi trường 21 ngày, mô phỏng những thay đổi thường gặp trong một gia đình ([[tbl:env]]).

| Môi trường | Ngày | Thay đổi | Kiểm tra điều gì |
|:---|:--|:-------|:------|
| MT1 | 1–21 | Nếp ban đầu: R1 có 3 thói quen, R2 có 3, chung của hộ 2 | Học từ đầu |
| MT2 | 22–42 | R2 đổi giờ uống thuốc từ 7:15 sang 9:00; thêm tập thể dục lúc 16:00 | Học mới, bỏ cái cũ |
| MT3 | 43–63 | R1 đi vắng | Không báo thói quen đã ngừng |
| MT4 | 64–84 | Trở lại đúng nếp của MT1 | Nhớ lại điều đã học |

Table: Bốn môi trường của dữ liệu mô phỏng {#tbl:env}

Mỗi thói quen xảy ra với xác suất 0,85 mỗi ngày, giờ bắt đầu lệch ngẫu nhiên với độ lệch chuẩn 12 phút. Ngoài ra, mỗi hoạt động có xác suất 0,3 xảy ra thêm một lần vào giờ bất kỳ, đóng vai trò nhiễu. Thí nghiệm lặp lại với 20 hạt giống ngẫu nhiên.

### Kết quả

{{T_ENV}}

Table: F1 trung bình từ ngày 22 đến 84 và số ngày cần để F1 trở lại từ 0,9 sau mỗi lần đổi môi trường (20 hạt giống; 21 nghĩa là không đạt trong cả môi trường) {#tbl:envres}

![F1 của tập thói quen theo ngày qua bốn môi trường, trung bình 20 hạt giống](figures/env.png){#fig:env width=14.5cm}

[[fig:env]] cho thấy mỗi cách học có một kiểu phản ứng riêng:

- *Học một lần* chỉ đúng khi nếp cũ quay lại. Ở MT3 nó vẫn báo ba thói quen của người đã đi vắng và giờ thuốc cũ, F1 còn 0,57.
- *Quét toàn bộ lịch sử* nhận ra thay đổi rất chậm, vì các ngày mới phải cân bằng với toàn bộ quá khứ: cần gần 19 ngày sau MT2 và không đạt lại mức 0,9 trong MT3.
- *Quét cửa sổ gần nhất* chính xác nhất khi nếp đã ổn định, nhưng ở MT4, F1 nằm ở mức 0,57 trong năm ngày vì cửa sổ 14 ngày không còn chứa nếp của R1. Cách này cũng phải giữ dữ liệu của 14 ngày.
- *Kiểu CASAS/PAM* nhận thói quen mới nhanh nhất (3,2 ngày sau MT2), nhưng chậm hơn PHCL khi phải bỏ thói quen đã ngừng (7,8 so với 6,5 ngày ở MT3) và khi trở lại nếp cũ (7,8 so với 6,3 ngày ở MT4).
- *PHCL* có F1 trung bình cao nhất, 0,938. Kiểm định Wilcoxon bắt cặp trên 20 hạt giống cho thấy chênh lệch với học một lần và hai cách quét là rõ ràng ($p<0{,}001$); chênh lệch với kiểu CASAS/PAM nhỏ, 0,004, và chỉ ở ranh giới ý nghĩa thống kê ($p=0{,}044$).

[[tbl:envphase]] tách F1 theo từng môi trường. PHCL không phải lúc nào cũng đứng đầu, nhưng là phương pháp duy nhất đạt trên 0,92 ở cả ba lần thay đổi: học mới, bỏ cái đã ngừng và nhớ lại.

{{T_ENVPHASE}}

Table: F1 trung bình trong từng môi trường sau khi nếp sống thay đổi {#tbl:envphase}

Ngày đầu của MT4, F1 của PHCL cũng xuống 0,57 như các phương pháp khác, vì không cách nào biết trước R1 sẽ về. Khác biệt nằm ở tốc độ hồi phục: sang ngày thứ hai PHCL đạt 0,80, trong khi quét cửa sổ vẫn ở 0,57.

### Vai trò của từng thành phần

{{T_ENVABL}}

Table: Bỏ từng thành phần của bộ nhớ thói quen trên bốn môi trường {#tbl:envabl}

*Hai độ mạnh* là thành phần quan trọng nhất: nếu chỉ dùng độ mạnh dài hạn, F1 giảm 0,076 và bộ nhớ gần như không theo kịp MT3 và MT4 (trên 20 ngày). *Gộp nút* đóng góp 0,059, vì không gộp thì cùng một thói quen bị báo hai lần. *Trạng thái ngủ* đóng góp 0,013 tính trung bình, và lợi ích của nó tập trung đúng chỗ thiết kế nhắm tới: trong MT4, F1 là 0,937 khi có trạng thái ngủ và 0,893 khi không có.

Bước gộp cũng có tác dụng ngoài PHCL. Khi bỏ bước này khỏi kiểu CASAS/PAM, F1 của nó giảm từ 0,934 xuống 0,829. Vì vậy, bản đối chứng được dùng trong mọi so sánh là bản *có* gộp, để kết quả phản ánh cơ chế nhớ và quên chứ không phải việc xử lý nút trùng.

## TN3: Thói quen trên dữ liệu thật

Thí nghiệm này tách riêng tầng 3: đầu vào là các lần thực hiện theo *nhãn thật*, để lỗi của tầng nhận dạng không ảnh hưởng.

![F1 dự báo ngày kế tiếp trên nửa sau dữ liệu của ba nhà](figures/real.png){#fig:real width=14.5cm}

{{T_REAL}}

Table: Dự báo ngày kế tiếp từ nhãn thật, nửa sau dữ liệu {#tbl:real}

Có ba nhận xét.

*Thứ nhất, tính trung bình, PHCL tốt hơn học một lần và hai cách quét.* Trung bình ba nhà, PHCL đạt 0,393, so với 0,274 của học một lần, 0,317 của quét toàn bộ lịch sử và 0,357 của quét cửa sổ. Chênh lệch rõ nhất ở Tulum2, nhà có dữ liệu dài nhất và nhiều hoạt động lặp lại trong ngày. Tuy vậy, PHCL không đứng đầu ở mọi nhà. Ở Cairo, dữ liệu chỉ dài 56 ngày, quét toàn bộ lịch sử tốt nhất (0,411); ở Tulum1, quét cửa sổ 14 ngày tốt nhất (0,544). Cả hai cách này đều phải giữ lại và quét lại các lần thực hiện cũ mỗi ngày, còn PHCL thì không.

*Thứ hai, PHCL và kiểu CASAS/PAM gần nhau về F1* (0,393 so với 0,380) nhưng khác nhau ở kiểu sai. PHCL có precision cao hơn ở cả ba nhà, tức là ít báo thói quen không xảy ra hơn; kiểu CASAS/PAM có recall cao hơn vì báo nhiều hơn. Xét từng nhà, PHCL hơn ở Tulum1, còn ở Cairo và Tulum2 thì kém một chút. Với ba nhà, chênh lệch này chưa đủ để kết luận phương pháp nào tốt hơn về dự báo.

*Thứ ba, về từng thành phần:* trên dữ liệu thật, bỏ hai độ mạnh hoặc trạng thái ngủ làm F1 trung bình giảm nhẹ (0,390 và 0,379), còn bỏ gộp nút lại tăng nhẹ (0,404), chủ yếu do Tulum2. Ở nhà này có những hoạt động diễn ra nhiều lần trong ngày, nên nhiều nút gần nhau có ích cho dự báo, dù làm danh sách thói quen khó đọc hơn.

### Bộ nhớ đọc được

[[fig:timeline]] vẽ các nút của R2 ở Cairo qua 56 ngày. Nút thức dậy khoảng 6:45 và nút uống thuốc khoảng 7:05 hình thành trong tuần đầu và được giữ suốt thời gian sau, dù hai việc chỉ cách nhau chừng hai mươi phút. Từ khoảng ngày 35, R2 có một số buổi sáng muộn; bộ nhớ tạo thêm nút thức dậy lúc 9:00 và uống thuốc lúc 9:15, rồi cho chúng ngủ khi các buổi đó không còn. Đi ngủ dời dần từ 20:10 sang 21:00 trong giai đoạn từ ngày 27, và bộ nhớ giữ cả hai giờ.

![Các nút thói quen của R2 ở Cairo qua thời gian. Chấm mờ: lần thực hiện theo nhãn; ô vuông: nút đang hoạt động; dấu chéo: nút đang ngủ](figures/timeline.png){#fig:timeline width=15cm}

[[tbl:final]] là toàn bộ thói quen gắn với từng người mà bộ nhớ đang giữ ở ngày cuối cùng của Cairo, kèm câu diễn giải sinh trực tiếp từ nút (yêu cầu Y5). Có thể thấy cả những nút còn yếu: R1 có ba nút đi ngủ ở gần nhau vì giờ ngủ của người này dao động, và bộ nhớ chưa dồn được về một giờ duy nhất.

{{T_FINAL}}

Table: Thói quen của từng cư dân ở Cairo, đọc từ bộ nhớ ở ngày cuối {#tbl:final}

## TN4: Từ cảm biến tới thói quen

Thí nghiệm cuối chạy cả ba tầng. Hai tuần đầu dùng nhãn thật để khởi tạo, sau đó bộ nhớ thói quen chỉ nhận các lần thực hiện do tầng nhận dạng *dự đoán*. Thói quen học được vẫn được chấm với nhãn thật của ngày kế tiếp.

{{T_E2E}}

Table: F1 dự báo ngày kế tiếp khi bộ nhớ PHCL nhận đầu vào từ các cách nhận dạng khác nhau {#tbl:e2e}

{{P_E2E}}

## Chi phí học tiếp

{{T_COST}}

Table: Chi phí của một lần học tiếp {#tbl:cost}

{{P_COST}}

## Thảo luận

### Đối chiếu với yêu cầu thiết kế

{{T_REQ}}

Table: Mức độ đáp ứng yêu cầu thiết kế {#tbl:reqres}

### Hạn chế

1. **Nhận dạng vẫn là nút thắt.** macro-F1 của tầng 2 còn thấp do nhiều hoạt động hiếm và buổi sáng có nhiều việc chồng lấn. Bộ nhớ thói quen lọc được một phần lỗi ngẫu nhiên nhưng không sửa được lỗi lặp lại hằng ngày, và trong TN4 còn kém quét cửa sổ khi đầu vào nhiễu.
2. **Tầng 2 vẫn cần nhãn hằng tuần.** Nhãn đến trễ dễ đáp ứng hơn nhãn tức thời, nhưng xin nhãn mỗi tuần trong nhiều tháng vẫn là gánh nặng cho người ở.
3. **Lợi thế về học mới và nhớ cũ được chứng minh trên dữ liệu mô phỏng.** Ngay cả ở đó, chênh lệch với kiểu CASAS/PAM cũng nhỏ; trên ba nhà thật, hai phương pháp gần nhau về F1. Muốn khẳng định trong đời thực cần dữ liệu dài hơn, có ghi lại các lần thay đổi nếp sống.
4. **Nhãn gắn người còn ít**, nhất là ở Tulum2, nên kết luận theo từng cư dân chủ yếu dựa vào Cairo và một phần Tulum1.
5. **Kết quả giới hạn ở ba nhà hai người** của cùng một bộ dữ liệu; chưa kiểm tra nhà từ ba người trở lên.

# Kết luận và hướng phát triển

## Kết luận

Dự án nghiên cứu cách học tiếp thói quen của từng cư dân trong nhà nhiều người, khi dữ liệu đến dần và nếp sống thay đổi. Kết quả chính gồm:

- **Phân tích cơ sở.** Dự án xác định được phần kế thừa và phần hạn chế của các kỹ thuật liên quan: phân đoạn cần tọa độ, học trực tuyến cần nhãn tức thời và dừng ở mức hoạt động trong luận án của Chen; một trọng số chung cho mọi lớp ở Learn++.NSE; một giá trị tiềm năng duy nhất và quên bằng cách xóa hẳn ở CASAS/PAM.
- **Kiến trúc PHCL** gồm ba tầng và hai vòng học tiếp, trong đó mỗi thành phần tương ứng với một hạn chế đã chỉ ra. Phần mới nhất là bộ nhớ thói quen với hai độ mạnh và trạng thái ngủ, cho phép phân biệt "đã từng là thói quen" với "đang là thói quen".
- **Kiểm chứng.** {{P_CONC}}

Dự án cũng cho thấy cách chấm học trực tuyến với nhãn tức thời có thể gây hiểu nhầm, vì một bộ dự đoán không học gì cũng đạt điểm rất cao trên dữ liệu CASAS.

## Hướng phát triển

- **Giảm nhu cầu nhãn:** chỉ hỏi người ở về những đoạn mà các chuyên gia bất đồng nhiều nhất, thay vì gán nhãn cả tuần.
- **Phản hồi từ tầng 3 về tầng 2:** dùng thói quen đã học làm thông tin tiên nghiệm cho nhận dạng, ví dụ khoảng 7 giờ sáng thì khả năng R2 uống thuốc cao hơn. Cần thiết kế cẩn thận để hệ thống không tự củng cố lỗi của mình.
- **Thói quen theo ngữ cảnh:** tách ngày thường và cuối tuần, và thói quen nối chuỗi (dậy, uống thuốc, ăn sáng).
- **Mở rộng dữ liệu:** kiểm tra trên nhà từ ba người, và trên dữ liệu dài có ghi lại thời điểm nếp sống thay đổi.

# Phụ lục A. Chạy lại thực nghiệm {.unnumbered}

Mã nguồn đặt tại https://github.com/nguyenbien8/multi-resident-habit-mining. Dữ liệu tải từ Zenodo (bản ghi 17180309), đặt vào `data/raw/casas/`.

```
pip install -e .
python -m mrhabits.experiments_v2 rec cairo       # TN1, lặp lại cho tulum1, tulum2
python -m mrhabits.experiments_v2 arf cairo       # ARF với nhãn tức thời
python -m mrhabits.experiments_v2 delay cairo shuffle   # ARF với nhãn trễ
python -m mrhabits.experiments_habit              # TN2, TN3, TN4, chi phí
python -m mrhabits.cost_rec                       # chi phí tầng 2
python du_an/figures.py                           # vẽ hình
```

| Mô-đun | Nội dung |
|:------|:---------|
| `io.py` | Đọc dữ liệu, ghép nhãn, lọc ngày |
| `topology.py` | Tầng 1: đồ thị cảm biến, vùng |
| `recognition.py` | Tầng 1: vector đặc trưng; giải mã thành lần thực hiện |
| `incremental.py` | Tầng 2: tập chuyên gia theo khối, bộ đệm phát lại |
| `memory.py` | Tầng 3: bộ nhớ thói quen; đối chứng kiểu CASAS/PAM |
| `environments.py` | Dòng dữ liệu mô phỏng bốn môi trường |
| `habit_stream.py` | Dòng theo ngày, cách chấm, phương pháp quét cửa sổ |

Table: Các mô-đun chính của mã nguồn {#tbl:mod}

# Phụ lục B. Kết quả nhận dạng theo từng hoạt động {.unnumbered}

{{T_PERACT}}

Table: F1 theo sự kiện của từng hoạt động ở Cairo, gộp mọi tuần sau giai đoạn khởi tạo {#tbl:peract}
