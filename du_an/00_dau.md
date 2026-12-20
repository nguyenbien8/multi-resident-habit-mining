# Tóm tắt

**Tóm tắt:** Nhà thông minh gắn cảm biến chuyển động có thể học thói quen của người ở mà không cần camera hay thiết bị đeo. Khi nhà có hai người, cảm biến chỉ cho biết có người đi qua chứ không cho biết đó là ai. Nếp sinh hoạt lại thay đổi theo thời gian, nên mô hình học một lần sẽ dần sai, còn học lại từ đầu mỗi khi có dữ liệu mới thì tốn kém và phải lưu nhật ký sinh hoạt lâu dài.

Dự án đề xuất PHCL, một kiến trúc học liên tục thói quen của từng cư dân. Kiến trúc được xây dựng từ việc phân tích và hiệu chỉnh các kỹ thuật đã có: phân đoạn và rừng ngẫu nhiên thích nghi trong luận án của Dong Chen, tập hợp bộ phân lớp theo khối và cơ chế thích nghi một giá trị tiềm năng của hệ thống CASAS. PHCL gồm ba tầng: biểu diễn sự kiện bằng đồ thị cảm biến học từ dữ liệu; nhận dạng cặp (cư dân, hoạt động) học tiếp theo tuần bằng một tập chuyên gia có trọng số riêng cho từng hoạt động; và bộ nhớ thói quen học tiếp theo ngày. Trong bộ nhớ, mỗi nút là một thói quen đọc được, có độ mạnh dài hạn, độ mạnh ngắn hạn và trạng thái ngủ để vừa thích nghi nhanh vừa không quên hẳn nếp cũ.

Thực nghiệm dùng dữ liệu mô phỏng bốn môi trường và ba nhà hai người của bộ CASAS. {{ABS_VN}}

***Từ khóa:*** *nhà thông minh nhiều người, học liên tục, nhận dạng hoạt động, học thói quen.*

# Abstract

**Abstract:** Smart homes equipped with motion sensors can learn the habits of their residents without cameras or wearable devices. When two people live together, however, a motion sensor only reports that someone passed by, not who it was. Daily routines also change over time: a model trained once gradually becomes outdated, while retraining from scratch whenever new data arrive is costly and requires keeping raw activity logs for a long time.

This project proposes PHCL (Per-resident Habit Continual Learning), an architecture that continually learns the habits of each resident. The design is derived from an analysis of existing techniques and their limitations: the segmentation and adaptive random forest approaches in the thesis of Dong Chen, block-based classifier ensembles, and the single-potential adaptation mechanism of the CASAS system. PHCL consists of three tiers. The first represents sensor events using a sensor graph learned from data instead of a floor plan. The second recognizes (resident, activity) pairs and is updated weekly through a bounded set of experts with activity-specific weights and a fixed-size replay buffer. The third is a habit memory updated daily. Each node of the memory is a readable habit, described by a resident, an activity and a typical time, and carries a long-term strength, a short-term strength and a dormant state, so that the system adapts quickly without completely forgetting earlier routines.

The architecture is evaluated on a simulated stream with four environments and on three two-resident homes from the CASAS collection. {{ABS_EN}}

***Keywords:*** *multi-resident smart home, continual learning, habit learning.*

# Lời cam đoan

Tôi là Nguyễn Văn Biển, mã sinh viên 23021477, lớp QH-2023-I/CQ-I-CS3, xin cam đoan dự án "Nghiên cứu phương pháp học liên tục thói quen sinh hoạt của từng cư dân trong nhà thông minh nhiều người" do tôi thực hiện dưới sự hướng dẫn của TS. Vũ Thị Hồng Nhạn.

Các số liệu trong báo cáo được sinh từ mã nguồn đi kèm và có thể chạy lại. Mọi nội dung tham khảo từ công trình khác đều được trích dẫn trong danh mục tài liệu tham khảo, không sao chép mà không ghi rõ nguồn.

Trong quá trình thực hiện, tôi có sử dụng trợ lý trí tuệ nhân tạo (Claude) để hỗ trợ tra cứu tài liệu, viết và rà soát mã nguồn, soạn thảo văn bản. Tôi đã xem xét nội dung cuối cùng và chịu trách nhiệm về báo cáo này.

::: {custom-style="KyTen"}
Hà Nội, ngày ..... tháng ..... năm 2026

**Sinh viên thực hiện**

\

\

**Nguyễn Văn Biển**
:::
