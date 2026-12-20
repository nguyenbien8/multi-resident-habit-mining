# Thiết kế kiến trúc PHCL

Chương này trình bày kiến trúc PHCL, đóng góp chính của dự án. Mục 3.1 nêu yêu cầu thiết kế, mục 3.2 mô tả kiến trúc tổng thể, các mục 3.3 đến 3.6 đi vào từng tầng: dữ liệu vào và ra, cấu trúc bên trong, công thức cập nhật và lý do của mỗi quyết định.

## Yêu cầu thiết kế

Từ phát biểu bài toán (mục 1.3) và các hạn chế đã phân tích ([[tbl:basis]]), kiến trúc cần đáp ứng năm yêu cầu:

- **Y1 – Theo từng cư dân.** Mỗi thói quen phải gắn với người thực hiện khi nhãn cho phép.
- **Y2 – Học tiếp không đọc lại lịch sử.** Chỉ dùng trạng thái đã lưu, dữ liệu mới và một bộ đệm có kích thước cố định.
- **Y3 – Chịu được nhãn đến trễ.** Nhãn của tầng nhận dạng có theo tuần, không phải ngay sau từng sự kiện.
- **Y4 – Cân bằng ổn định và mềm dẻo.** Nhận ra thói quen mới trong vài ngày, nhưng không xóa thói quen cũ chỉ vì một đợt gián đoạn.
- **Y5 – Đọc được.** Trạng thái đã học phải diễn giải được thành câu "ai, việc gì, khoảng mấy giờ, đều đến mức nào".

## Kiến trúc tổng thể

[[fig:arch]] trình bày kiến trúc PHCL. Dữ liệu đi từ trái sang phải qua ba tầng.

**Tầng 1 – Biểu diễn** biến dòng sự kiện thô thành vector đặc trưng cho từng sự kiện. Tầng này học cấu trúc không gian của ngôi nhà từ hai tuần đầu, không cần sơ đồ.

**Tầng 2 – Nhận dạng học tiếp theo khối** ước lượng xác suất của từng cặp (cư dân, hoạt động) tại mỗi sự kiện. Bên trong là một tập *chuyên gia*, mỗi chuyên gia học từ một tuần dữ liệu. Khi có nhãn của tuần mới, tầng này thêm một chuyên gia chứ không huấn luyện lại. Đầu ra được giải mã thành các *lần thực hiện*, ví dụ "R2 uống thuốc lúc 07:12".

**Tầng 3 – Bộ nhớ thói quen** nhận các lần thực hiện của mỗi ngày và cập nhật một tập nút, mỗi nút là một thói quen của một người. Cuối ngày, các nút ở trạng thái *hoạt động* chính là tập thói quen $H_d$.

![Kiến trúc tổng thể của PHCL. Mũi tên liền: luồng suy luận. Mũi tên đứt: hai vòng học tiếp, theo tuần ở tầng nhận dạng và theo ngày ở tầng bộ nhớ](figures/arch.png){#fig:arch width=16cm}

### Hai vòng học tiếp

**Vì sao có hai vòng học tiếp?** Hai mức thay đổi với tốc độ khác nhau và cần loại tín hiệu khác nhau. Quan hệ giữa cảm biến và hoạt động thay đổi chậm và cần nhãn, nên học theo tuần. Giờ giấc sinh hoạt thay đổi nhanh hơn và chỉ cần kết quả nhận dạng, không cần nhãn, nên học theo ngày. Nếu gộp hai mức vào một mô hình thì mỗi lần người ở đổi giờ sinh hoạt lại phải chờ nhãn mới học được.

| Thành phần | Nhịp cập nhật | Cần nhãn? | Trạng thái được lưu | Giới hạn kích thước |
|:-----|:---|:---|:------|:-----|
| Tầng 1 | Một lần, sau 2 tuần đầu | Không | Đồ thị cảm biến, vùng | Theo số cảm biến |
| Tầng 2 | Mỗi tuần | Có, đến trễ | Tối đa 5 chuyên gia, bộ đệm mẫu | Cố định |
| Tầng 3 | Mỗi ngày | Không | Tập nút thói quen | Theo số thói quen |

Table: Nhịp học và trạng thái lưu của từng tầng {#tbl:loops}

### Giao diện giữa các tầng

Các tầng chỉ trao đổi với nhau qua những cấu trúc dữ liệu đơn giản ([[tbl:io]]), nên có thể thay từng tầng mà không phải sửa tầng khác. Ví dụ, có thể thay rừng ngẫu nhiên bằng mạng nơ-ron ở tầng 2 miễn là đầu ra vẫn là các lần thực hiện. Tính chất này cũng cho phép kiểm chứng riêng từng tầng: trong TN3, đầu vào của tầng 3 là lần thực hiện theo nhãn thật thay cho đầu ra của tầng 2.

| Từ → đến | Cấu trúc trao đổi | Ví dụ |
|:---|:------|:------|
| Cảm biến → tầng 1 | (thời điểm, mã cảm biến) | (06:19:51, M021) |
| Tầng 1 → tầng 2 | Vector đặc trưng $x_i$ của từng sự kiện | Đang ở vùng bếp, 6 giờ 19, ít nhảy xa |
| Tầng 2 → tầng 3 | Lần thực hiện (cư dân, hoạt động, giờ bắt đầu) | (R2, uống thuốc, 06:19) |
| Tầng 3 → người dùng | Thói quen (cư dân, hoạt động, giờ, độ mạnh) | (R2, uống thuốc, 07:10, 0,46) |

Table: Cấu trúc dữ liệu trao đổi giữa các tầng {#tbl:io}

### Vòng đời của hệ thống

Khi lắp đặt ở một nhà mới, hệ thống đi qua ba giai đoạn:

1. *Khởi tạo (hai tuần đầu):* thu dữ liệu và nhãn, học đồ thị cảm biến, huấn luyện chuyên gia đầu tiên, và cho bộ nhớ học từ nhãn.
2. *Vận hành hằng ngày:* tầng 1 và tầng 2 xử lý sự kiện, không cần nhãn; cuối ngày tầng 3 cập nhật bộ nhớ và đưa ra $H_d$.
3. *Cập nhật hằng tuần:* khi có nhãn của tuần vừa qua, tầng 2 học thêm một chuyên gia, cập nhật bộ đệm rồi bỏ dữ liệu thô của tuần đó.

Nếu một tuần không có nhãn, giai đoạn 3 được bỏ qua: tầng 2 giữ nguyên, còn tầng 3 vẫn tiếp tục học từ kết quả nhận dạng. Nhờ tách hai vòng, thiếu nhãn làm chậm việc học ở tầng 2 nhưng không làm dừng toàn hệ thống.

## Tầng 1: Biểu diễn

**Đầu vào:** dòng sự kiện $(t_i,s_i)$. **Đầu ra:** vector $x_i$ cho mỗi sự kiện.

### Đồ thị cảm biến học từ dữ liệu

Chen gom cảm biến theo tọa độ. PHCL thay tọa độ bằng *hành vi di chuyển*: hai cảm biến gần nhau thì người đi từ cái này thường kích hoạt cái kia ngay sau đó. Gọi $n_{uv}$ là số lần sự kiện ở $u$ được nối tiếp bởi sự kiện ở $v$ trong vòng 5 giây, tính trên hai tuần đầu và lấy đối xứng. Hai cảm biến được nối cạnh nếu tỉ lệ chuyển tiếp, theo ít nhất một chiều, đạt từ 8%:

$$ (u,v)\in E \iff \max\left(\frac{n_{uv}}{\sum_k n_{uk}},\ \frac{n_{uv}}{\sum_k n_{vk}}\right)\ge 0{,}08. $$ {#eq:graph}

Ngưỡng 8% loại các *chuyển tiếp giả*: khi hai người di chuyển cùng lúc ở hai nơi, hai sự kiện liên tiếp có thể thuộc hai người, nhưng những cặp như vậy xuất hiện rải rác nên tỉ lệ thấp. Từ đồ thị này, khoảng cách $\mathrm{hop}(u,v)$ là số cạnh ít nhất giữa hai cảm biến, và *vùng* là các cụm thu được bằng phân cụm phổ [@vonluxburg2007spectral]. [[fig:topo]] là đồ thị học được của nhà Cairo chỉ từ 14 ngày đầu. So với các phòng đọc từ sơ đồ mặt bằng của bộ dữ liệu [@casas2025floorplans], cách chia vùng này đạt chỉ số Rand hiệu chỉnh (ARI) 0,69, trong đó 1 là trùng khớp hoàn toàn và 0 là mức ngẫu nhiên.

![Đồ thị cảm biến của nhà Cairo, học từ chuyển tiếp giữa các sự kiện trong 14 ngày đầu; màu là vùng](figures/topology.png){#fig:topo width=11cm}

### Vector đặc trưng của một sự kiện

Mỗi sự kiện $e_i$ được mô tả bằng cửa sổ 20 sự kiện kết thúc tại nó, tức là chỉ nhìn quá khứ. [[tbl:feat]] liệt kê các nhóm đặc trưng.

| Nhóm | Số chiều | Thông tin mang lại |
|:------|:---|:--------|
| Tần suất từng cảm biến trong cửa sổ | $|S|$ | Vừa đi qua những đâu |
| Cảm biến hiện tại (one-hot) | $|S|$ | Đang ở đâu |
| Vùng hiện tại (one-hot) | số vùng | Đang ở "phòng" nào |
| $\sin$, $\cos$ của giờ; cuối tuần | 3 | Thời điểm, liên tục qua nửa đêm |
| Độ dài cửa sổ; khoảng cách tới sự kiện trước | 2 | Nhịp di chuyển |
| Số cảm biến phân biệt | 1 | Di chuyển rộng hay hẹp |
| Tỉ lệ nhảy xa | 1 | Dấu hiệu có hơn một người |

Table: Các nhóm đặc trưng của vector $x_i$ {#tbl:feat}

**Tỉ lệ nhảy xa** là nơi ý tưởng "vị trí mang thông tin về người" của Chen được đưa vào dưới dạng mềm:

$$ j_i=\frac{1}{20}\sum_{k=i-19}^{i}\mathbf{1}\big[\mathrm{hop}(s_{k-1},s_k)\ge 3\ \wedge\ t_k-t_{k-1}\le 10\text{ giây}\big]. $$ {#eq:jump}

Một người khó đi qua ba bước trên đồ thị trong 10 giây, nên $j_i$ lớn gợi ý rằng có hai người đang di chuyển. Khác với luật tách cứng, mô hình tự học nên tin đặc trưng này đến đâu.

## Tầng 2: Nhận dạng học tiếp theo khối

**Đầu vào:** $x_i$; nhãn của mỗi tuần, đến sau khi tuần kết thúc. **Đầu ra:** xác suất $p_k(x_i)$ cho từng cặp (cư dân, hoạt động) $k$.

### Phát biểu đa nhãn

Chen xử lý hoạt động song song bằng nhãn gộp: mỗi tổ hợp là một lớp. Trên nhà Tulum2, số lớp gộp lên tới 122, trong khi chỉ có 16 hoạt động. PHCL dùng *đa nhãn*: mỗi sự kiện có vector nhãn $y_i\in\{0,1\}^K$, với $y_{ik}=1$ nếu $t_i$ nằm trong một lần thực hiện của cặp $k$. Nhờ vậy, "R1 thức dậy" và "R2 uống thuốc" có thể cùng đúng, và tên người nằm sẵn trong nhãn (yêu cầu Y1).

### Cấu trúc tập chuyên gia

Tầng 2 giữ tối đa $M=5$ chuyên gia. Chuyên gia $b$ là một rừng ngẫu nhiên [@breiman2001rf] nhỏ gồm 50 cây, sinh ra ở tuần $b$, kèm theo vector điểm $q_b\in[0,1]^K$ ghi độ tin cậy của nó *đối với từng hoạt động*. Xác suất cuối cùng là trung bình có trọng số theo từng hoạt động:

$$ p_k(x)=\frac{\sum_b w_{bk}\,p_{bk}(x)}{\sum_b w_{bk}} $$ {#eq:expert}

trong đó $B$ là tuần hiện tại, $\tau=4$ tuần, và $w_{bk}$ là trọng số của chuyên gia $b$ đối với hoạt động $k$:

$$ w_{bk}=\begin{cases} q_{bk}\,e^{-(B-b)/\tau} & \text{nếu } b \text{ đã học } k\\ 0 & \text{nếu chưa.}\end{cases} $$ {#eq:wbk}

 So với một trọng số chung cho cả bộ phân lớp như Learn++.NSE, cách này cho phép chuyên gia cũ vẫn giữ tiếng nói với hoạt động mà tuần mới không có, và chuyên gia chưa từng thấy một hoạt động không kéo xác suất của hoạt động đó xuống.

![Thiết kế tầng nhận dạng: thêm chuyên gia mới sau mỗi tuần, trọng số riêng cho từng hoạt động, bộ đệm phát lại kích thước cố định](figures/tier2.png){#fig:tier2 width=16cm}

*Ví dụ.* Giả sử có ba chuyên gia như trong [[fig:tier2]], đang ở ngay sau tuần 3, và cần tính xác suất "uống thuốc" cho một sự kiện lúc 7 giờ ở bếp. Chuyên gia tuần 2 chưa từng thấy việc uống thuốc nên có trọng số 0. Chuyên gia tuần 1 có điểm 0,4 và đã cách hai tuần, chuyên gia tuần 3 có điểm 0,5:

$$ w_1=0{,}4\,e^{-2/4}=0{,}24,\qquad w_2=0,\qquad w_3=0{,}5\,e^{0}=0{,}50 . $$ {#eq:exw}

Nếu hai chuyên gia này cho xác suất lần lượt là 0,8 và 0,6 thì kết quả là $(0{,}24\cdot0{,}8+0{,}50\cdot0{,}6)/0{,}74\approx0{,}66$. Với trọng số chung cho cả bộ phân lớp, chuyên gia tuần 2 sẽ tham gia với xác suất 0 và kéo kết quả xuống còn khoảng 0,4, có thể dưới ngưỡng quyết định.

### Bộ đệm phát lại

Nếu chuyên gia mới chỉ học từ một tuần, nó sẽ không biết các hoạt động hiếm. Bộ đệm giữ tối đa 400 sự kiện cho mỗi hoạt động và 2.000 sự kiện nền (không thuộc hoạt động nào), chọn ngẫu nhiên từ dữ liệu tuần mới trộn với bộ đệm cũ. Kích thước bộ đệm không tăng theo thời gian (Y2), và vì chọn *theo từng hoạt động* nên việc hiếm như uống thuốc không bị lấn át bởi việc phổ biến như ăn tối.

### Quy trình cập nhật mỗi tuần

Điểm quan trọng là thứ tự: *đo trước, học sau*. Khi nhãn của tuần mới về, các chuyên gia hiện có được chấm trên tuần đó trước khi bất kỳ ai học từ nó. Nhờ vậy điểm $q_{bk}$ và ngưỡng quyết định $\theta_k$ phản ánh khả năng dự đoán dữ liệu chưa thấy:

$$ q_{bk}\leftarrow\tfrac12 q_{bk}+\tfrac12 F1_{bk},\qquad \theta_k\leftarrow\tfrac12\theta_k+\tfrac12\arg\max_{\theta}F1_k(\theta). $$ {#eq:score}

Hai công thức chỉ áp dụng cho hoạt động có mặt trong tuần mới; hoạt động vắng mặt giữ nguyên giá trị cũ, vì không có bằng chứng gì để thay đổi.

```
Thuật toán 1. Học tiếp một tuần ở tầng nhận dạng
Vào:  dữ liệu tuần mới (X, Y); tập chuyên gia E; bộ đệm D; ngưỡng θ
1   với mỗi chuyên gia b trong E:                      // đo trước khi học
2       cập nhật điểm q[b,k] với mọi hoạt động k có trong Y
3   cập nhật ngưỡng θ[k] với mọi hoạt động k có trong Y
4   huấn luyện chuyên gia mới trên (X, Y) ∪ D
5   điểm khởi tạo của chuyên gia mới = điểm cao nhất hiện có theo từng hoạt động
6   thêm chuyên gia mới vào E; nếu |E| > M thì bỏ chuyên gia có
    (điểm trung bình × hệ số suy giảm) nhỏ nhất
7   D ← chọn cân bằng theo hoạt động từ (X, Y) ∪ D
Ra:   E, D, θ đã cập nhật; dữ liệu thô của tuần được bỏ đi
```

### Giải mã thành lần thực hiện

Xác suất được làm trơn bằng trung bình của 5 sự kiện gần nhất rồi so với $\theta_k$. Các sự kiện dương của cùng một hoạt động cách nhau không quá 10 phút được nối thành một lần thực hiện; lần chỉ có một sự kiện bị bỏ. Ví dụ, các dự đoán "ăn sáng" lúc 07:05, 07:08 và 07:15 thành một lần ăn sáng bắt đầu lúc 07:05. Tầng 3 chỉ nhận *giờ bắt đầu* của các lần thực hiện này.

## Tầng 3: Bộ nhớ thói quen

**Đầu vào:** các lần thực hiện của một ngày. **Đầu ra:** tập thói quen đang có hiệu lực $H_d$. Đây là phần thiết kế mới của dự án.

### Cấu trúc một nút

Bộ nhớ là một tập nút, chia theo cặp (cư dân, hoạt động). [[tbl:node]] liệt kê các thuộc tính của một nút.

| Ký hiệu | Ý nghĩa | Vai trò |
|:--|:------|:-------|
| $c$ | Giờ điển hình, trên vòng 24 giờ | Nội dung của thói quen |
| $s^L$ | Độ mạnh dài hạn | Tính ổn định: thói quen này đều đến mức nào |
| $s^S$ | Độ mạnh ngắn hạn | Tính mềm dẻo: mấy ngày gần đây còn làm không |
| $A$ | Tuổi (số ngày từ khi tạo) | Tránh kết luận vội với nút mới |
| $h$ | Số lần được ghép | Quyết định tốc độ học của $c$ |
| $z$ | Trạng thái | Ứng viên, hoạt động hoặc ngủ |

Table: Thuộc tính của một nút trong bộ nhớ thói quen {#tbl:node}

So với giá trị tiềm năng $Q$ duy nhất của CASAS/PAM (công thức [[eq:pam]]), việc tách $s^L$ và $s^S$ cho phép trả lời riêng hai câu hỏi mà một con số không trả lời được cùng lúc: "đây có phải thói quen lâu năm không?" và "nó còn đang diễn ra không?".

### Bước 1: Ghép lần thực hiện với nút

Cuối ngày $d$, với mỗi cặp $(r,a)$ có tập giờ bắt đầu $\{h_1,\dots\}$ và tập nút $\{c_1,\dots\}$, chênh lệch được tính trên vòng 24 giờ để 23:50 và 00:10 chỉ cách nhau 20 phút:

$$ \delta(h,c)=\big((h-c+12)\bmod 24\big)-12 . $$ {#eq:delta}

Việc ghép một–một dùng thuật toán Hungary [@kuhn1955hungarian] để tổng chênh lệch nhỏ nhất, chỉ chấp nhận cặp có $|\delta|\le w=30$ phút. Ghép một–một bảo đảm một lần uống thuốc không được tính cho hai thói quen.

### Bước 2: Cập nhật nút

Đặt $y=1$ nếu nút được ghép hôm nay, ngược lại $y=0$. Hai độ mạnh là trung bình mũ với hai hằng số thời gian $T_L>T_S$:

$$ s^{L}\leftarrow e^{-1/T_L}s^{L}+(1-e^{-1/T_L})\,y,\qquad s^{S}\leftarrow e^{-1/T_S}s^{S}+(1-e^{-1/T_S})\,y . $$ {#eq:strength}

Trung bình mũ bắt đầu từ 0 nên thấp giả tạo với nút còn trẻ; độ mạnh dùng để quyết định được hiệu chỉnh theo tuổi:

$$ \hat s^{\,\bullet}=\frac{s^{\,\bullet}}{1-e^{-A/T_\bullet}} . $$ {#eq:corr}

Nếu người ở làm việc đó với xác suất ổn định $p$ mỗi ngày thì $\hat s^{\,\bullet}$ có kỳ vọng xấp xỉ $p$, nên $\hat s^L\ge\varphi$ chính là dạng học tiếp của điều kiện tần suất "ít nhất tỉ lệ $\varphi$ số ngày" trong định nghĩa thói quen.

Giờ điển hình dịch dần về phía quan sát mới, với tốc độ học giảm theo số lần ghép nhưng không về 0:

$$ c\leftarrow \big(c+\eta\,\delta(h,c)\big)\bmod 24,\qquad \eta=\max\!\left(\eta_{\min},\tfrac1h\right). $$ {#eq:center}

Giai đoạn đầu ($\eta=1/h$), $c$ là trung bình cộng của các quan sát. Về sau ($\eta=\eta_{\min}$), $c$ vẫn bám theo được khi giờ sinh hoạt trôi dần.

### Bước 3: Chèn nút mới

Lần thực hiện không ghép được và cách mọi nút cùng loại hơn 30 phút sẽ tạo một nút *ứng viên* tại chính giờ đó. Ứng viên chưa phải thói quen; nó chỉ là giả thuyết cần được xác nhận bằng các ngày sau. Nhờ vậy việc làm một lần không thành thói quen giả.

### Bước 4: Gộp nút trùng

Do tâm di chuyển, hai nút cùng loại có thể trôi lại gần nhau. Nếu khoảng cách dưới $r_{merge}=30$ phút, nút yếu hơn bị gộp vào nút mạnh hơn, trừ khi nút yếu có độ mạnh ngắn hạn cao hơn. Ngoại lệ này bảo vệ trường hợp thói quen vừa dời giờ: nút mới tuy còn trẻ nhưng đang được dùng, còn nút cũ đang tắt.

### Bước 5: Chuyển trạng thái

[[fig:state]] mô tả vòng đời của một nút.

![Vòng đời của một nút trong bộ nhớ thói quen](figures/state.png){#fig:state width=15cm}

- **Ứng viên → hoạt động:** tuổi từ 5 ngày và $\hat s^L\ge\varphi$, hoặc $\hat s^S\ge\varphi+0{,}15$. Điều kiện thứ hai cho phép nhận nhanh một thói quen mới đang diễn ra đều; ngưỡng cao hơn bù cho việc có ít bằng chứng hơn.
- **Ứng viên → xóa:** tuổi từ 5 ngày mà cả hai độ mạnh dưới 0,15.
- **Hoạt động → ngủ:** $\hat s^S<0{,}2$, tức là mấy ngày gần đây hầu như không làm.
- **Ngủ → hoạt động:** $\hat s^S\ge\varphi-0{,}1$. Nút còn nguyên giờ điển hình và không phải chờ đủ tuổi, nên nhớ lại nhanh hơn học mới.
- **Ngủ → xóa:** ngủ quá 60 ngày. Giới hạn này giữ cho bộ nhớ không phình ra.

Với $\varphi=0{,}4$ được chọn ở mục 4.3, ngưỡng vào là 0,40 (dài hạn) hoặc 0,55 (ngắn hạn), ngưỡng nhớ lại là 0,30 và ngưỡng ra là 0,20. Khoảng cách giữa ngưỡng vào và ngưỡng ra tạo *độ trễ* có chủ đích, tránh việc một thói quen bật tắt liên tục khi tần suất dao động quanh ngưỡng.

Trạng thái *ngủ* là câu trả lời của thiết kế cho yêu cầu Y4: nút ngủ không được báo là thói quen hiện tại (mềm dẻo), nhưng nội dung vẫn còn (ổn định).

```
Thuật toán 2. Học tiếp một ngày ở bộ nhớ thói quen
Vào:  tập nút N[r,a]; các lần thực hiện G[r,a] của ngày d
1   với mỗi cặp (r, a) có trong N hoặc G:
2       ghép một-một nút với lần thực hiện, |δ| ≤ 30 phút        // Hungary
3       với mỗi nút: cập nhật tuổi, hai độ mạnh; nếu được ghép thì cập nhật c
4       lần thực hiện không ghép, cách mọi nút > 30 phút → nút ứng viên mới
5       gộp các nút cách nhau < 30 phút
6       chuyển trạng thái: ứng viên / hoạt động / ngủ / xóa
Ra:   H_d = { (r, a, c) : nút ở trạng thái hoạt động }
```

### Ví dụ chạy từng bước

[[tbl:trace]] theo dõi nút "R2 uống thuốc" qua một tình huống minh họa: R2 uống thuốc đều khoảng 7 giờ, từ ngày 21 chuyển sang 9 giờ, rồi từ ngày 36 trở lại 7 giờ. Các giá trị được tính bằng chính mã nguồn của dự án.

{{TRACE}}

Table: Bộ nhớ khi R2 đổi giờ uống thuốc từ 7 giờ sang 9 giờ rồi quay lại (dữ liệu minh họa) {#tbl:trace}

Bảng cho thấy ba điều. Thói quen mới lúc 9 giờ được nhận sau năm ngày, đúng bằng tuổi tối thiểu. Nút 7 giờ chuyển sang ngủ ở ngày thứ tám sau khi đổi, nhưng độ mạnh dài hạn vẫn còn 0,57. Khi nếp cũ quay lại, nút 7 giờ hoạt động trở lại chỉ sau hai ngày, nhanh hơn so với học mới. Cái giá phải trả là có những ngày chuyển tiếp mà bộ nhớ báo cả hai giờ cùng lúc: ba ngày ở lần đổi thứ nhất (ngày 25 đến 27) và sáu ngày ở lần đổi thứ hai (ngày 37 đến 42).

### Phân tích đáp ứng của bộ nhớ

Vì hai độ mạnh là trung bình mũ, có thể tính trước bộ nhớ phản ứng nhanh hay chậm thay vì chỉ đo bằng thực nghiệm. Xét thói quen ổn định được làm với xác suất $p$ mỗi ngày, khi đó $\hat s^S\approx p$. Nếu người ở ngừng hẳn, sau $d$ ngày $\hat s^S\approx p\,e^{-d/T_S}$, và nút chuyển sang ngủ khi giá trị này xuống dưới 0,2:

$$ d_{\text{ngủ}}\approx T_S\,\ln\frac{p}{0{,}2}. $$ {#eq:sleep}

Với $T_S=5$ và $p=1$, công thức cho 8,0 ngày, đúng với ngày thứ tám quan sát được ở [[tbl:trace]]. Cũng trong thời gian đó, độ mạnh dài hạn chỉ giảm còn $e^{-8/21}\approx0{,}68$ lần giá trị cũ, nên thông tin "đây từng là thói quen lâu năm" vẫn còn.

[[tbl:resp]] kiểm tra công thức và so sánh hai cách quên. Mỗi dòng là trung bình 4.000 lần mô phỏng: làm đều 30 ngày, nghỉ 21 ngày, rồi làm lại.

{{T_RESP}}

Table: Số ngày để bộ nhớ nhận, cho ngủ và nhớ lại một thói quen {#tbl:resp}

Công thức [[eq:sleep]] sát với mô phỏng, lệch dưới một ngày. Quan trọng hơn, nhờ trạng thái ngủ, thói quen cũ được nhận lại sau 2 đến 4 ngày, trong khi nếu xóa hẳn thì phải mất 5 đến 6 ngày như học mới. Đây là lợi ích trực tiếp của việc không xóa.

## Phân tích chi phí

Gọi $n_{ra}$ là số nút và $m_{ra}$ là số lần thực hiện trong ngày của cặp $(r,a)$. Chi phí mỗi ngày của tầng 3 chủ yếu nằm ở bước ghép, $O\big(\sum_{r,a}\max(n_{ra},m_{ra})^3\big)$. Hai đại lượng này thường chỉ vài đơn vị và *không phụ thuộc số ngày đã qua*. Ngược lại, quét cửa sổ trên toàn bộ lịch sử tốn $O(|G|\cdot n)$ mỗi ngày, với $|G|=288$ tâm và $n$ là số lần thực hiện từ trước tới nay, nên tăng dần theo thời gian.

Ở tầng 2, mỗi tuần chỉ huấn luyện một rừng 50 cây trên dữ liệu một tuần cộng bộ đệm cố định. Huấn luyện lại từ đầu phải dùng toàn bộ dữ liệu đã có, nên chi phí cộng dồn tăng theo bình phương số tuần.

## Các phương án đã cân nhắc

Mỗi quyết định thiết kế đều có phương án khác. [[tbl:alt]] ghi lại các phương án chính và lý do không chọn.

| Quyết định | Phương án khác | Lý do không chọn |
|:----|:-----|:--------|
| Hai tầng học riêng | Một mô hình học thẳng từ cảm biến ra thói quen | Mỗi lần đổi giờ sinh hoạt phải chờ nhãn mới học được; khó biết lỗi nằm ở đâu |
| Học theo tuần | Học ngay sau từng sự kiện | Cần nhãn tức thời, không có trong nhà thật |
| Đa nhãn | Nhãn gộp theo tổ hợp | Số lớp tăng theo số tổ hợp (122 lớp ở Tulum2), mỗi lớp ít mẫu |
| Rừng ngẫu nhiên nhỏ mỗi tuần | Tinh chỉnh một mạng nơ-ron | Mỗi tuần ít dữ liệu; tinh chỉnh dễ gây quên thảm họa; rừng huấn luyện trong vài giây trên CPU |
| Bộ đệm cân bằng theo hoạt động | Chọn mẫu ngẫu nhiên đều | Hoạt động hiếm gần như không có mặt trong bộ đệm |
| Nút thói quen | Biểu đồ tần suất theo 48 khung 30 phút | Thói quen nằm ở ranh giới hai khung bị tách đôi; không có khái niệm tuổi, trạng thái của từng thói quen |
| Hai độ mạnh | Một giá trị tiềm năng | Không phân biệt được "thói quen cũ đang tạm nghỉ" với "việc mới làm vài lần" |
| Ngủ rồi mới xóa | Xóa ngay khi yếu | Nếp cũ quay lại phải học lại từ đầu |

Table: Các phương án thiết kế đã cân nhắc {#tbl:alt}

## Đối chiếu thiết kế với yêu cầu

| Yêu cầu | Thành phần đáp ứng | Kiểm chứng |
|:-----|:--------|:----|
| Y1 Theo từng cư dân | Đa nhãn có tên người; nút chia theo (cư dân, hoạt động) | TN3, TN4 |
| Y2 Không đọc lại lịch sử | Tập chuyên gia giới hạn, bộ đệm cố định, nút | TN1, TN3 |
| Y3 Nhãn đến trễ | Cập nhật theo tuần, đo trước học sau | TN1 |
| Y4 Ổn định và mềm dẻo | Hai độ mạnh, trạng thái ngủ, độ trễ giữa hai ngưỡng | TN2 |
| Y5 Đọc được | Mỗi nút là một câu "ai, việc gì, mấy giờ" | TN3 |

Table: Yêu cầu, thành phần thiết kế và thí nghiệm kiểm chứng {#tbl:req}
