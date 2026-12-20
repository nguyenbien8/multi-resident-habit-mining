# Mở đầu

## Đặt vấn đề

Nhà thông minh gắn cảm biến môi trường (cảm biến chuyển động, cảm biến cửa, cảm biến nhiệt độ) có thể ghi lại sinh hoạt của người ở mà không cần camera và không bắt họ đeo thiết bị [@cook2013casas; @bouchabou2021survey]. Từ nhật ký cảm biến nhiều ngày, hệ thống có thể học được *thói quen*: một người thường thức dậy, uống thuốc, ăn tối hay đi ngủ vào khoảng mấy giờ. Thói quen là nền cho các ứng dụng chăm sóc tại nhà, vì chỉ khi biết nếp sinh hoạt thường ngày thì mới nhận ra điều khác thường.

Có hai đặc điểm của đời sống thật khiến việc học thói quen khó hơn so với trong phòng thí nghiệm.

*Thứ nhất, nhà thường có nhiều hơn một người.* Cảm biến chuyển động chỉ biết có người đi qua chứ không biết đó là ai. Khi hai người cùng ở nhà, sự kiện của họ trộn vào một luồng duy nhất. Muốn học thói quen của từng người, trước hết phải xác định được ai đang làm gì.

*Thứ hai, thói quen thay đổi theo thời gian.* Người ở có thể đổi giờ uống thuốc, bắt đầu một việc mới, đi vắng vài tuần rồi quay lại nếp cũ. Một mô hình học một lần rồi giữ nguyên sẽ dần sai. Nếu mỗi lần có dữ liệu mới lại học lại từ đầu trên toàn bộ lịch sử thì chi phí tăng mãi, phải lưu dữ liệu riêng tư lâu dài, và thói quen cũ đã mất vẫn kéo kết quả về phía quá khứ.

Vì vậy, trọng tâm của dự án không dừng ở việc tìm thói quen từ một tập dữ liệu có sẵn, mà là **cách hệ thống học tiếp sau khi đã học xong, khi mỗi ngày lại có dữ liệu mới**.

## Khó khăn và thử thách

Học tiếp trên dữ liệu đến dần gặp một mâu thuẫn đã được biết từ lâu, gọi là *thế lưỡng nan ổn định – mềm dẻo* (stability–plasticity dilemma) [@grossberg1988]:

- **Tính ổn định:** giữ được điều đã học. Nếu R1 đi vắng hai tuần, hệ thống không nên quên hẳn thói quen của R1.
- **Tính mềm dẻo:** tiếp nhận nhanh điều mới. Nếu R2 chuyển giờ uống thuốc từ 7 giờ sang 9 giờ, hệ thống phải nhận ra sau vài ngày chứ không phải sau vài tháng.

Với nhà nhiều người, mâu thuẫn này xuất hiện ở *hai mức* cùng lúc. Ở mức nhận dạng, quan hệ giữa chuỗi cảm biến và hoạt động thay đổi dần. Ở mức thói quen, bản thân giờ giấc và tần suất của hoạt động thay đổi. Các nghiên cứu trước thường chỉ xử lý một trong hai mức, hoặc chỉ xét nhà một người (Chương 2).

## Phát biểu bài toán

Cho một nhà có tập cư dân $P=\{R_1,R_2\}$ và tập cảm biến chuyển động $S$. Dữ liệu đến theo thời gian dưới dạng dòng sự kiện $e_i=(t_i,s_i)$, trong đó $t_i$ là thời điểm và $s_i\in S$ là cảm biến vừa kích hoạt; sự kiện không cho biết ai gây ra. Một phần dữ liệu có nhãn dạng (cư dân, hoạt động) kèm thời điểm bắt đầu và kết thúc; nhãn của một tuần chỉ có sau khi tuần đó kết thúc.

**Đầu ra.** Sau mỗi ngày $d$, hệ thống đưa ra tập thói quen đang có hiệu lực $H_d=\{(r,a,c)\}$, trong đó $r$ là cư dân (hoặc $H$ nếu nhãn không ghi người), $a$ là hoạt động và $c$ là giờ điển hình.

**Định nghĩa thói quen.** Hoạt động $a$ của cư dân $r$ là một thói quen quanh giờ $c$ nếu trong giai đoạn đang xét, nó bắt đầu trong khoảng $[c-w,\,c+w]$ ở ít nhất một tỉ lệ $\varphi$ số ngày. Dự án cố định $w=30$ phút; ngưỡng $\varphi$ là tham số, được chọn trên phần đầu của dữ liệu và giữ nguyên khi đánh giá (mục 4.3).

**Ràng buộc của học liên tục.** Để tính $H_d$, hệ thống chỉ được dùng trạng thái đã lưu ở ngày $d-1$ và dữ liệu mới của ngày $d$ (hoặc của tuần mới, với tầng nhận dạng), cộng với một bộ đệm có kích thước cố định. Không được đọc lại toàn bộ lịch sử.

## Mục tiêu và phạm vi

Mục tiêu của dự án là **thiết kế một kiến trúc học liên tục thói quen của từng cư dân trong nhà nhiều người**, đặt tên là **PHCL** (*Per-resident Habit Continual Learning*), và kiểm chứng các quyết định thiết kế bằng thực nghiệm. Cụ thể:

1. Phân tích các kỹ thuật mà nghiên cứu trước đã dùng, chỉ ra phần kế thừa được, phần còn hạn chế và cách hiệu chỉnh.
2. Thiết kế kiến trúc gồm tầng biểu diễn, tầng nhận dạng học tiếp theo khối và tầng bộ nhớ thói quen học tiếp theo ngày.
3. Cài đặt và đo khả năng học mới, nhớ cũ, chi phí, so với các cách làm đối chứng.

*Trong phạm vi:* nhà hai người, cảm biến chuyển động gắn cố định, dữ liệu công khai, đánh giá ngoại tuyến nhưng đưa dữ liệu vào theo đúng thứ tự thời gian. *Ngoài phạm vi:* camera, thiết bị đeo, mô hình ngôn ngữ lớn, nhà từ ba người trở lên, tự thu thập dữ liệu, và các ứng dụng xây trên thói quen như nhắc nhở hay điều khiển thiết bị.

## Đối tượng và phương pháp nghiên cứu

*Đối tượng nghiên cứu* là dòng sự kiện của cảm biến môi trường trong nhà hai người và các phương pháp học tiếp trên dòng dữ liệu đó.

*Phương pháp nghiên cứu* kết hợp phân tích và thực nghiệm. Trước hết, dự án phân tích các kỹ thuật đã có để tìm hạn chế cụ thể đối với bài toán. Mỗi hạn chế được chuyển thành một yêu cầu thiết kế, rồi thành một thành phần của kiến trúc. Cuối cùng, mỗi quyết định thiết kế được kiểm tra bằng cách so với phương pháp đối chứng và với chính kiến trúc khi bỏ thành phần đó đi.

## Ý nghĩa khoa học và thực tiễn

*Về khoa học*, dự án đưa một cách tổ chức việc học liên tục theo hai mức cho nhà nhiều người, và một cấu trúc bộ nhớ trong đó "đã từng là thói quen" và "đang là thói quen" được tách riêng.

*Về thực tiễn*, bộ nhớ thói quen luôn phản ánh nếp sinh hoạt hiện tại mà không phải lưu dài hạn nhật ký sinh hoạt thô. Đây là điều kiện cần cho các ứng dụng chăm sóc người cao tuổi tại nhà chạy trong nhiều tháng, dù bản thân các ứng dụng đó nằm ngoài phạm vi của dự án.

## Đóng góp

- **Kiến trúc PHCL** tách việc học liên tục thành hai vòng có nhịp khác nhau: vòng theo tuần cho nhận dạng và vòng theo ngày cho thói quen. Đây là đóng góp chính.
- **Tầng bộ nhớ thói quen** dạng tập nút có hai độ mạnh (dài hạn, ngắn hạn) và ba trạng thái (ứng viên, hoạt động, ngủ), với quy tắc ghép, chèn, gộp, ngủ và xóa. Thiết kế này hiệu chỉnh cơ chế một giá trị tiềm năng của CASAS [@rashidi2009casas].
- **Chỉ ra vấn đề trong cách đánh giá học trực tuyến của nghiên cứu nền**: khi nhãn đúng đến ngay sau mỗi sự kiện, một bộ dự đoán không học gì cũng đạt điểm rất cao; dự án vì vậy đánh giá với nhãn đến trễ một tuần.
- **Mã nguồn và quy trình thực nghiệm** tái lập được, gồm cả dòng dữ liệu bốn môi trường để đo khả năng học mới và nhớ cũ.

## Cấu trúc báo cáo

Chương 2 phân tích các kỹ thuật liên quan và rút ra cơ sở thiết kế. Chương 3 trình bày kiến trúc PHCL và thiết kế chi tiết từng tầng. Chương 4 trình bày dữ liệu, cài đặt và kết quả thực nghiệm. Chương 5 tổng kết và nêu hướng phát triển.

# Tổng quan và cơ sở thiết kế

Chương này không liệt kê mọi nghiên cứu về nhà thông minh, mà đi theo đúng chuỗi kỹ thuật dẫn tới thiết kế ở Chương 3: nhận dạng hoạt động trong nhà nhiều người, học liên tục, và học thói quen. Với mỗi kỹ thuật, báo cáo nêu nó làm gì, hạn chế ở đâu đối với bài toán, và phần nào được kế thừa hay hiệu chỉnh.

## Nhận dạng hoạt động từ cảm biến môi trường

Quy trình thông thường gồm bốn bước: chia dòng sự kiện thành cửa sổ, trích đặc trưng, phân lớp và suy ra hoạt động [@bouchabou2021survey]. Bước chia cửa sổ ảnh hưởng nhiều tới các bước sau, và có ba cách thường dùng:

- *Theo thời gian:* mỗi cửa sổ dài một khoảng cố định, ví dụ 60 giây. Cách này đơn giản nhưng không hợp với cảm biến môi trường, vì có lúc cả giờ không có sự kiện nào, có lúc vài chục sự kiện trong một phút.
- *Theo số sự kiện:* mỗi cửa sổ chứa một số sự kiện cố định, nên độ dài thời gian tự co giãn theo nhịp sinh hoạt.
- *Theo hoạt động:* tìm điểm bắt đầu và kết thúc của từng hoạt động rồi mới phân lớp. Cách này cho cửa sổ "sạch" nhất nhưng phụ thuộc vào bước phân đoạn, và khó áp dụng khi hai hoạt động xen kẽ nhau.

Krishnan và Cook đề xuất gán nhãn cho *từng sự kiện* dựa trên cửa sổ các sự kiện ngay trước nó [@krishnan2014streaming]. Cách này phù hợp với dữ liệu dạng dòng vì không cần biết trước điểm bắt đầu và kết thúc của hoạt động, nên được dự án kế thừa.

Khi nhà có nhiều người, hai hoạt động có thể diễn ra song song và sự kiện của chúng xen kẽ nhau [@benmansour2015survey]. Có hai hướng xử lý. Hướng thứ nhất gán mỗi sự kiện cho một người rồi mới nhận dạng, gọi là liên kết dữ liệu; sMRT [@wang2021smrt] và phương pháp dựa trên quá trình quyết định Markov của Chen, Cumin và cộng sự [@chen2026mdp] thuộc hướng này. Hướng thứ hai nhận dạng trực tiếp cặp (cư dân, hoạt động). Dữ liệu được dùng không có nhãn người cho từng sự kiện mà chỉ có nhãn cho từng hoạt động, nên dự án đi theo hướng thứ hai.

## Nghiên cứu nền: luận án của Dong Chen (2021)

Luận án tiến sĩ của Dong Chen [@chen2021thesis] là nghiên cứu nền của dự án vì xử lý trọn vẹn ba khâu của bài toán nhận dạng trong nhà nhiều người: phân đoạn, phân lớp và nhận dạng trực tuyến.

### Phân đoạn bằng Fuzzy C-means và phát hiện điểm thay đổi

**Kỹ thuật.** Ý tưởng là hai cảm biến ở xa nhau khó do cùng một người kích hoạt gần như đồng thời. Chen gom cảm biến theo *vị trí* bằng Fuzzy C-means, chia dòng sự kiện thành các nhóm theo cụm, rồi dùng phát hiện điểm thay đổi (CPD) trong từng nhóm để tìm ranh giới giữa hai hoạt động [@chen2021fcmcpd].

Khác với phân cụm cứng, Fuzzy C-means cho mỗi cảm biến $X_i$ một *mức độ thuộc về* $U_{ij}\in[0,1]$ đối với từng cụm $j$ có tâm $V_j$, với $\sum_j U_{ij}=1$ [@bezdek1984fcm]. Thuật toán tìm $U$ và $V$ làm nhỏ nhất tổng

$$ J(U,V)=\sum_{i=1}^{N}\sum_{j=1}^{C}U_{ij}^{\,m}\,\lVert X_i-V_j\rVert^2 , $$ {#eq:fcm}

bằng cách lặp luân phiên hai phép cập nhật

$$ U_{ij}=\frac{1}{\sum_{k=1}^{C}\left(\frac{\lVert X_i-V_j\rVert}{\lVert X_i-V_k\rVert}\right)^{\frac{2}{m-1}}},\qquad V_j=\frac{\sum_i U_{ij}^{\,m}X_i}{\sum_i U_{ij}^{\,m}}, $$ {#eq:fcmu}

trong đó $m>1$ là hệ số mờ và $X_i$ là tọa độ của cảm biến trên sơ đồ nhà. Sau khi có cụm, hai sự kiện liên tiếp thuộc hai cụm khác hẳn nhau được đưa vào hai chuỗi con. Trong mỗi chuỗi con, CPD tính một điểm thay đổi giữa hai cửa sổ kề nhau; điểm vượt ngưỡng đánh dấu ranh giới giữa hai hoạt động.

*Ví dụ:* dòng sự kiện M20, M19, M21, M05, M18 có M05 thuộc cụm khác với các cảm biến còn lại. Phương pháp tách M05 sang chuỗi con thứ hai, với giả định rằng một người khác đã kích hoạt nó.

**Hạn chế với bài toán này.** Phương pháp cần tọa độ của cảm biến, trong khi nhiều nhà trong bộ CASAS không kèm tọa độ, chỉ có ảnh sơ đồ. Việc tách cứng theo vị trí cũng sai khi hai người ở cùng một phòng, hoặc khi một người đi nhanh qua hai khu vực.

**Phần kế thừa.** Giữ ý tưởng "vị trí mang thông tin về người", nhưng *học* quan hệ gần nhau từ chính dữ liệu thay vì dùng tọa độ, và đưa vị trí vào làm *đặc trưng* cho mô hình thay vì làm luật tách cứng (mục 3.3).

### Phân lớp bằng TRANS-BiGRU

**Kỹ thuật.** Chen kết hợp Transformer với GRU hai chiều để học quan hệ theo thứ tự trong cửa sổ sự kiện, so sánh với khoảng mười lăm mô hình khác và cho kết quả tốt nhất trong các thí nghiệm của luận án.

**Hạn chế với bài toán này.** Đây là mô hình học *ngoại tuyến*: khi có dữ liệu mới phải huấn luyện lại, còn nếu chỉ tinh chỉnh trên dữ liệu mới thì mạng nơ-ron có xu hướng quên kiến thức cũ, hiện tượng được gọi là *quên thảm họa* [@mccloskey1989]. Chính Chen cũng nêu rằng mô hình huấn luyện ngoại tuyến không phù hợp để dùng lâu dài vì hoạt động và thói quen của người ở có thể thay đổi.

### Nhận dạng trực tuyến bằng LED-ARF

**Kỹ thuật.** Để học trực tuyến, Chen dùng rừng ngẫu nhiên thích nghi (Adaptive Random Forest, ARF) [@gomes2017arf]. ARF gồm nhiều cây Hoeffding, mỗi cây học dần từ từng mẫu.

Cây Hoeffding [@domingos2000hoeffding] không cần lưu dữ liệu: tại mỗi lá, nó chỉ giữ thống kê và đợi tới khi đủ mẫu để chắc chắn thuộc tính nào tốt nhất. Cận Hoeffding cho biết sau $n$ mẫu, trung bình quan sát được lệch khỏi trung bình thật không quá

$$ \epsilon=\sqrt{\frac{\rho^2\ln(1/\delta)}{2n}} $$ {#eq:hoeff}

với xác suất $1-\delta$, trong đó $\rho$ là miền giá trị của thước đo. Khi thuộc tính tốt nhất hơn thuộc tính thứ hai một lượng lớn hơn $\epsilon$, lá được chia. Nhờ vậy cây lớn dần theo dòng dữ liệu mà không đọc lại mẫu cũ.

Để theo kịp thay đổi, mỗi cây trong ARF đi kèm một bộ phát hiện trôi khái niệm, thường là ADWIN [@bifet2007adwin]. ADWIN giữ một cửa sổ sai số gần đây; nếu cắt được cửa sổ thành hai phần có trung bình khác nhau đáng kể, nó kết luận phân phối đã đổi và bỏ phần cũ. Khi có cảnh báo, ARF nuôi một cây dự bị; khi xác nhận có trôi, cây dự bị thay cây cũ. Chen thay bộ phát hiện đơn lẻ bằng LED, một tập hợp bộ phát hiện có trọng số theo độ trễ và tỉ lệ báo nhầm:

$$ W=\alpha\,W_{FP}+(1-\alpha)\,W_{DD},\qquad W\leftarrow\beta\,W+(1-\beta)\,W_{\text{trước}}, $$ {#eq:led}

trong đó $W_{FP}$ và $W_{DD}$ là trọng số theo tỉ lệ báo nhầm và theo độ trễ phát hiện, $\alpha$ cân bằng hai tiêu chí còn $\beta$ điều chỉnh mức kế thừa trọng số trước đó. Hai hoạt động song song được xử lý bằng *nhãn gộp*: mỗi tổ hợp hoạt động là một lớp riêng. LED-ARF đạt độ chính xác 83,5–85,8% trên bộ CASAS nhiều người.

**Hạn chế với bài toán này.** Có bốn điểm:

1. *Nhãn phải đến ngay.* Mô hình dự đoán một sự kiện rồi học liền bằng nhãn đúng của sự kiện đó. Trong nhà thật không ai gán nhãn từng giây; chính luận án cũng nêu việc lấy nhãn là một thách thức.
2. *Cách chấm bị lợi từ nhãn tức thời.* Các sự kiện liền nhau thường cùng nhãn. Žliobaitė và cộng sự chỉ ra rằng với dữ liệu phụ thuộc thời gian, bộ dự đoán "lặp lại nhãn vừa rồi" có thể đạt điểm cao dù không học gì [@zliobaite2015]. Mục 4.4 cho thấy điều này xảy ra trên chính dữ liệu CASAS.
3. *Nhãn gộp tăng theo số tổ hợp.* Nhà càng nhiều hoạt động song song thì càng nhiều lớp, mỗi lớp càng ít mẫu.
4. *Dừng ở mức hoạt động.* Mô hình cho biết "lúc này đang làm gì" nhưng không lưu lại "thường ngày làm gì, lúc mấy giờ". Luận án ghi nhận đây là hạn chế: các phương pháp chỉ nhận ra hoạt động hiện tại.

## Học liên tục

### Khái niệm và các nhóm phương pháp

*Học liên tục* (continual learning, còn gọi là incremental hay lifelong learning) nghiên cứu cách một mô hình học từ dữ liệu đến dần mà không phải học lại từ đầu và không quên điều đã học. Van de Ven và cộng sự phân ba tình huống: tăng dần theo nhiệm vụ, theo miền và theo lớp [@vandeven2022]. Bài toán của dự án có cả hai tình huống sau: cùng một hoạt động nhưng cách thể hiện thay đổi (theo miền), và hoạt động mới xuất hiện (theo lớp).

Sự thay đổi của dữ liệu theo thời gian, gọi là *trôi khái niệm*, cũng có nhiều dạng [@gama2014drift]. [[tbl:drift]] liệt kê bốn dạng và biểu hiện tương ứng trong nếp sinh hoạt. Dạng *tái diễn* đáng chú ý nhất đối với dự án, vì nó đòi hỏi hệ thống nhớ được điều đã từng học.

| Dạng trôi | Đặc điểm | Ví dụ trong nhà thông minh |
|:---|:------|:------|
| Đột ngột | Đổi hẳn từ một thời điểm | R2 được bác sĩ đổi giờ uống thuốc |
| Từ từ | Giá trị dịch dần | Giờ dậy muộn dần khi vào đông |
| Xen kẽ | Cũ và mới cùng xuất hiện một thời gian | Đang chuyển từ ăn tối ở nhà sang ăn ngoài |
| Tái diễn | Trạng thái cũ quay lại | R1 đi vắng ba tuần rồi trở về |

Table: Các dạng trôi khái niệm và biểu hiện trong sinh hoạt {#tbl:drift}

Các phương pháp thường được chia thành ba nhóm [@delange2022survey]: *phát lại* (giữ một phần mẫu cũ và học lại cùng mẫu mới), *điều chuẩn* (hạn chế thay đổi các tham số quan trọng với kiến thức cũ) và *cô lập tham số* (dành phần mô hình riêng cho từng giai đoạn). Trong nhận dạng hoạt động từ cảm biến, Jha và cộng sự so sánh thực nghiệm nhiều phương pháp, trong đó có dữ liệu nhà thông minh, và cho thấy phát lại là hướng cạnh tranh nhưng phải trả bằng bộ nhớ [@jha2021continual].

### Tập hợp bộ phân lớp theo khối

Với dữ liệu đến theo lô, Learn++.NSE huấn luyện một bộ phân lớp mới cho mỗi lô và kết hợp chúng bằng bỏ phiếu có trọng số, trọng số dựa trên sai số gần đây của từng bộ [@elwell2011nse]. Khi lô thứ $t$ đến, mỗi bộ phân lớp $h_k$ đã có được chấm trên lô này, cho sai số $\epsilon_k^t$ và sai số chuẩn hóa $\beta_k^t=\epsilon_k^t/(1-\epsilon_k^t)$. Các sai số chuẩn hóa qua nhiều lô được lấy trung bình có trọng số $\omega$, ưu tiên các lô gần đây, rồi đổi thành trọng số bỏ phiếu:

$$ W_k^t=\log\frac{1}{\bar\beta_k^t},\qquad \bar\beta_k^t=\sum_{j=0}^{t-k}\omega_k^{t-j}\,\beta_k^{t-j},\qquad H^t(x)=\arg\max_c\sum_k W_k^t\,\mathbf{1}[h_k(x)=c]. $$ {#eq:nse}

Bộ phân lớp đoán tốt ở các lô gần đây có tiếng nói lớn. Cách làm này có hai điểm hợp với bài toán của dự án: nhãn chỉ cần có *theo lô*, và bộ phân lớp cũ vẫn được giữ nên có thể hữu ích trở lại khi môi trường cũ quay về.

**Hạn chế với bài toán này.** Mỗi bộ phân lớp có *một* trọng số chung cho mọi lớp. Trong nhà nhiều người, một tuần có thể chứa nhiều bữa ăn nhưng không có lần uống thuốc nào; bộ phân lớp của tuần đó giỏi nhận ra bữa ăn nhưng không biết gì về uống thuốc. Ngoài ra số bộ phân lớp tăng mãi theo thời gian. Dự án hiệu chỉnh bằng trọng số *riêng cho từng hoạt động*, bộ đệm phát lại cân bằng lớp và giới hạn số chuyên gia (mục 3.4).

## Học và thích nghi thói quen

### CASAS và cơ chế giá trị tiềm năng

Rashidi và Cook xây dựng hệ thống CASAS, trong đó thuật toán FPAM tìm các mẫu hoạt động thường xuyên và có chu kỳ, mô hình HAM lưu chúng, và thành phần PAM thích nghi khi mẫu thay đổi [@rashidi2009casas]. Mỗi hoạt động có một *giá trị tiềm năng* $Q$. Khi có bằng chứng ủng hộ, $Q$ tăng; theo thời gian, $Q$ giảm dần:

$$ Q\leftarrow Q+\alpha\, r,\qquad Q\leftarrow Q-\varepsilon\,\frac{\Delta t}{\theta}, $$ {#eq:pam}

với $r\in[-1,1]$ là bằng chứng, $\alpha$ là tốc độ học và $\varepsilon$ là tốc độ suy giảm. Khi $Q$ xuống dưới ngưỡng, hoạt động bị loại khỏi mô hình, tức là bị quên.

Đây là cơ chế học tiếp gần nhất với mục tiêu của dự án, nhưng còn ba hạn chế:

1. Các tác giả giới hạn ở *nhà một người*; dữ liệu của nhiều người nếu có sẽ bị mô hình hóa như một thực thể chung.
2. Chỉ có *một giá trị độ mạnh*. Nếu đặt tốc độ suy giảm lớn thì thích nghi nhanh nhưng vài ngày gián đoạn đã đủ làm mất thói quen; nếu đặt nhỏ thì thói quen đã bỏ vẫn tồn tại lâu. Đây chính là thế lưỡng nan ổn định – mềm dẻo. Chẳng hạn với $\alpha=0{,}3$ và mức giảm 0,03 mỗi ngày, một thói quen lâu năm có $Q=1$ cần mười ngày gián đoạn mới xuống dưới ngưỡng 0,7; tăng mức giảm lên 0,1 thì chỉ cần ba ngày, nhưng khi đó một đợt về quê ngắn ngày cũng làm mất thói quen.
3. *Quên là xóa hẳn.* Khi nếp cũ quay lại, hệ thống phải học lại từ đầu.

### Khai phá mẫu sinh hoạt và phát hiện thay đổi

DISCOVER tìm các mẫu sinh hoạt từ dữ liệu cảm biến bằng học tự giám sát và phân cụm, với rất ít nhãn [@karpekov2025discover]. Azefack và cộng sự phát hiện thay đổi hành vi bằng cách phân cụm các khoảng thời gian theo giờ bắt đầu và thời lượng hoạt động [@azefack2020]. X-BCD kết hợp phát hiện điểm thay đổi với theo dõi sự tiến hóa của các cụm [@civitarese2026xbcd]. Các phương pháp này trả lời "nếp sinh hoạt có thay đổi không", thường bằng cách phân tích lại cả một giai đoạn dữ liệu, và không tách thói quen theo từng cư dân trong nhà nhiều người.

Một cách trực tiếp khác là *quét cửa sổ* trên toàn bộ lịch sử: với mỗi giờ $c$, đếm số ngày có hoạt động trong $[c-w,c+w]$ và giữ các giờ đạt ngưỡng. Cách này bám sát định nghĩa thói quen nhưng là học theo lô: phải giữ mọi lần thực hiện, và mỗi ngày quá khứ có trọng số như nhau nên chậm nhận ra thay đổi.

### Mạng có cấu trúc thay đổi được

Để dung hòa ổn định và mềm dẻo, một dòng nghiên cứu khác cho phép *cấu trúc* của mô hình thay đổi. Growing Neural Gas chèn nút mới vào vùng có sai số lớn [@fritzke1994gng], nhưng ở vùng chồng lấn sai số luôn cao nên số nút tăng không ngừng. Life-long Learning Cell Structures theo dõi *sai số dài hạn và ngắn hạn* của mỗi nút để quyết định khi nào nên chèn, khi nào nên giữ nguyên [@hamker2001llcs].

Dự án vay mượn hai ý tưởng của dòng này cho tầng thói quen: kho tri thức là một *tập nút có thể chèn và xóa*, và mỗi nút mang *hai thước đo với hai hằng số thời gian*. Điểm khác là nút không biểu diễn một vùng của không gian đặc trưng mà biểu diễn một thói quen cụ thể, đọc được bởi con người: ai, việc gì, mấy giờ.

## Tổng hợp cơ sở thiết kế

[[tbl:basis]] tóm tắt kỹ thuật kế thừa, hạn chế và hiệu chỉnh. Cột cuối cùng là đầu vào trực tiếp cho thiết kế ở Chương 3.

| Nghiên cứu | Kỹ thuật | Hạn chế với bài toán | Hiệu chỉnh trong PHCL |
|:---|:-----|:-----|:------|
| Chen 2021, phân đoạn | Fuzzy C-means theo tọa độ cảm biến, CPD | Cần tọa độ; tách cứng sai khi hai người ở gần nhau | Đồ thị cảm biến học từ dữ liệu; vị trí là đặc trưng, không phải luật |
| Chen 2021, LED-ARF | Rừng thích nghi, phát hiện trôi, nhãn gộp | Cần nhãn tức thời; nhãn gộp tăng theo tổ hợp; dừng ở mức hoạt động | Học theo tuần với nhãn trễ; đa nhãn; thêm tầng thói quen |
| Learn++.NSE 2011 | Mỗi lô một bộ phân lớp, bỏ phiếu có trọng số | Một trọng số cho mọi lớp; số bộ phân lớp tăng mãi | Trọng số theo từng hoạt động; bộ đệm phát lại; giới hạn số chuyên gia |
| CASAS/PAM 2009 | Một giá trị tiềm năng, suy giảm, xóa | Một người; một độ mạnh; quên là mất hẳn | Nút theo từng cư dân; hai độ mạnh; trạng thái ngủ |
| LLCS 2001 | Nút có sai số dài hạn và ngắn hạn | Dùng cho không gian đặc trưng, khó đọc | Nút là thói quen có nghĩa (ai, việc gì, mấy giờ) |

Table: Cơ sở thiết kế: kế thừa, hạn chế và hiệu chỉnh {#tbl:basis}

Khoảng trống còn lại, trong phạm vi các tài liệu đã khảo sát, là chưa có thiết kế nào *nối* việc học tiếp ở mức nhận dạng với việc học tiếp ở mức thói quen cho từng người trong nhà nhiều người. PHCL được thiết kế để lấp khoảng trống này.
