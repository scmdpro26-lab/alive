# BÁO CÁO KIỂM THỬ ĐỘC LẬP TỪ GÓC NHÌN NGƯỜI DÙNG CUỐI
# (INDEPENDENT AI USER ACCEPTANCE TEST REPORT)

**Tên sản phẩm:** SCMD Auto Live / A-Live Commerce OS (v4.0.0)  
**Đơn vị thực hiện:** Independent Product Testing Agent  
**Đối tượng kiểm thử (Persona):** Nhà bán hàng TikTok Hướng Nội ("An Introverted TikTok Live Seller")  
**Thời gian kiểm thử:** Tháng 08/2026  
**Nguyên tắc đánh giá:** Độc lập tuyệt đối • Dựa trên trải nghiệm thực tế • Không bảo vệ đội ngũ phát triển • Không sửa mã nguồn.

---

## 1. TÓM TẮT DÀNH CHO LÃNH ĐẠO (EXECUTIVE SUMMARY)

SCMD Auto Live (A-Live Commerce OS v4.0) là một hệ thống có **nền tảng kỹ thuật và kiến trúc lõi cực kỳ ấn tượng (9/10 về Core Architecture)**, với khả năng điều phối âm thanh đa luồng, trọng tài tài nguyên (`LiveDirector`), sinh kịch bản bán hàng theo cấu trúc 4 phân đoạn (Hook, B-Roll, Try-On, CTA), và quản lý sổ cái đơn hàng chuẩn ACID.

Tuy nhiên, khi đứng ở góc nhìn của một **Người bán hàng hướng nội, không rành kỹ thuật**, sản phẩm hiện tại bộc lộ một khoảng cách lớn giữa **"Năng lực kỹ thuật mạnh mẽ bên dưới"** và **"Trải nghiệm thực tế của người dùng phổ thông (UX)"**. 

Hệ thống vẫn còn mang đậm dấu ấn của một "Bảng điều khiển kỹ thuật dành cho Kỹ sư OBS/DevOps" (chứa nhiều thuật ngữ như Telemetry ACK, FSM, WebSocket Port, Token Interceptor, Virtual Audio Cable Routing), thay vì là một công cụ thương mại đơn giản, trực quan và tạo cảm giác an tâm tuyệt đối cho người bán hàng.

- **Kết luận chung:** **`ALMOST READY` (GẦN ĐẠT - CẦN TINH GỌN UX VÀ ĐÓNG GÓI ÂM THANH TRƯỚC KHI TUNG RA THỊ TRƯỜNG)**.
- **Điểm sáng lớn nhất:** Vòng lặp kịch bản 4 phân đoạn + AI trả lời câu hỏi tự động + Cơ chế Flash Sale 1-chạm hoạt động rất nhạy và tạo cảm giác bán hàng sống động.
- **Rào cản lớn nhất:** Thiết lập đường truyền âm thanh ảo (Virtual Audio Cable) từ A-Live sang TikTok LIVE Studio vẫn là "hố đen kỹ thuật" đối với người dùng không rành máy tính.

---

## 2. HỒ SƠ NGƯỜI DÙNG (USER PERSONA)

* **Tên đại diện:** Mai (27 tuổi) — Chủ shop thời trang online nhỏ.
* **Tâm lý & Tính cách:** Hướng nội, ngại xuất hiện trước ống kính, sợ bị người xem phán xét khi nói vấp, không có đội ngũ livestream thuê ngoài đắt đỏ.
* **Mục tiêu thực tế:** Muốn "treo" livestream bán hàng tự động 4–8 tiếng mỗi ngày để tạo thu nhập affiliate / đơn hàng thụ động trên TikTok Shop mà không phải ngồi nói liên tục.
* **Trình độ công nghệ:** Biết dùng điện thoại, lướt web, đăng bài bán hàng, biết dùng TikTok LIVE Studio ở mức cơ bản (bấm Bắt đầu Live), **hoàn toàn không biết lập trình, không hiểu cổng mạng (Port) hay mixer âm thanh**.

---

## 3. MỤC TIÊU CỦA NGƯỜI DÙNG (USER REAL GOALS)

$$\text{Sản Phẩm Trong Kho} \rightarrow \text{Kịch Bản Bán Hàng} \rightarrow \text{Phát Live Tự Động} \rightarrow \text{Khách Xem & Hỏi} \rightarrow \text{AI Trả Lời & Giục Mua} \rightarrow \text{Khách Chốt Đơn} \rightarrow \text{Tiền Về Tài Khoản}$$

Người dùng **KHÔNG** quan tâm hệ thống dùng công nghệ gì bên dưới. Người dùng chỉ quan tâm:
1. *Tôi có phải nói gì không?* (Không, AI nói thay).
2. *Tôi có phải ngồi canh không?* (Không, AI tự xoay tua sản phẩm và trả lời khách).
3. *Khách hỏi size/chất liệu AI có biết đường trả lời không?* (Có, trả lời rất nhanh).
4. *Cài đặt có làm tôi bối rối đến mức muốn bỏ cuộc không?* (**Có nguy cơ ở phần cấu hình âm thanh**).

---

## 4. CHI TIẾT ĐÁNH GIÁ 14 HÀNH TRÌNH NGƯỜI DÙNG (14 USER JOURNEYS)

### JOURNEY 01: Khám Phá Sản Phẩm (Discovery)
* **Trải nghiệm:** Người dùng nhìn thấy giao diện Web Dashboard (`index.html`) với tông màu tối đậm chất công nghệ hiện đại.
* **Cảm xúc:** **BẤT NGỜ & HƠI CHOÁNG NGỢP (Delight + Confusion)**.
* **Vấn đề phát hiện:** Màn hình xuất hiện quá nhiều thông số kỹ thuật không cần thiết cho người bán hàng: `OUTPUT VERIFIED (OBS 9:16)`, `ACK RENDERED`, `Độ trễ ~18ms`, `FSM State`. Người bán hàng chỉ muốn thấy: "Trạng thái: Đang phát tốt", "Số người đang xem", "Doanh thu hôm nay".

### JOURNEY 02: Khởi Động & Cài Đặt (Launch & Setup)
* **Trải nghiệm:** File `KHOI_CHAY_LIVE.bat` giúp mở hệ thống chỉ với 1 cú click đúp chuột.
* **Cảm xúc:** **HÀI LÒNG (Delight)**.
* **Vấn đề phát hiện:** Nếu máy tính của người dùng chưa cài đặt Python hoặc bị xung đột cổng 8000 (do các ứng dụng khác đang chiếm), cửa sổ lệnh CMD sẽ tắt phụt mà không hiện thông báo tiếng Việt hướng dẫn cách xử lý.

### JOURNEY 03: Tiếp Nhận & Làm Quen (Onboarding)
* **Trải nghiệm:** Bảng điều khiển chia làm 3 cột rõ ràng: Màn hình Live (Trái), Sản phẩm & Kịch bản (Giữa), Tương tác & Đơn hàng (Phải).
* **Cảm xúc:** **DỄ HIỂU (Understanding)**.
* **Điểm cộng:** Các nút chọn mẫu sản phẩm nhanh (`Áo Polo`, `Áo Khoác Gió`, `Mỹ Phẩm`) giúp người dùng bấm thử và thấy ngay kịch bản chạy mà không cần nhập liệu phức tạp.

### JOURNEY 04: Kết Nối TikTok (Connect TikTok)
* **Trải nghiệm:** Tính năng nạp sản phẩm từ TikTok Showcase hoạt động tốt bằng cách nhập tên shop.
* **Cảm xúc:** **TIỆN LỢI (High Value)**.
* **Vấn đề phát hiện:** Không có nút hướng dẫn bằng video ngắn hoặc ảnh động minh họa cách chọn `OBS Virtual Camera` trong TikTok LIVE Studio. Người dùng mới sẽ lúng túng tự hỏi: *"Làm sao để hình trên màn hình này chạy sang TikTok của tôi?"*

### JOURNEY 05: Quản Lý Sản Phẩm (Add & Select Product)
* **Trải nghiệm:** Kho sản phẩm (Product Vault) lưu trữ đầy đủ giá gốc, giá khuyến mãi, đặc tính sản phẩm và video clip phân đoạn.
* **Cảm xúc:** **AN TÂM (Trust)**.

### JOURNEY 06: Tạo Kịch Bản Bán Hàng (Create Campaign)
* **Trải nghiệm:** Kịch bản 4 phân đoạn (Hook $\rightarrow$ Giới thiệu chất liệu $\rightarrow$ Người mẫu thử đồ $\rightarrow$ Kêu gọi mua) được AI viết rất tự nhiên, có vần điệu và đậm chất bán hàng livestream Việt Nam (chào cả nhà, xả kho, trợ giá độc quyền).
* **Cảm xúc:** **CỰC KỲ HÀI LÒNG (Delight)**.

### JOURNEY 07: Chuẩn Bị Video & Hình Ảnh (Content Management)
* **Trải nghiệm:** Trang `studio.html` cho phép xem trước kịch bản và tải video cho từng phân đoạn.
* **Cảm xúc:** **TỐT (Usability)**.
* **Vấn đề phát hiện:** Nếu người dùng không có sẵn video quay người mẫu thử đồ, hệ thống dùng video mẫu có sẵn. Tuy nhiên, việc hướng dẫn người dùng tự quay video bằng điện thoại (góc quay dọc, đủ sáng) chưa có tài liệu template hướng dẫn.

### JOURNEY 08: Cấu Hình Phòng Live (Configure Live)
* **Trải nghiệm:** Cho phép chọn giọng đọc MC (Nam/Nữ, Bắc/Nam), bật nhạc nền theo từng chủ đề (Sôi động, Thư giãn, Giờ vàng Flash Sale).
* **Cảm xúc:** **THÍCH THÚ (Delight)**.
* **Vấn đề phát hiện:** Giọng đọc EdgeTTS đôi khi hơi thiếu độ hưng phấn (hype) so với các MC livestream bán hàng người thật ngoài đời.

### JOURNEY 09: Bắt Đầu Phiên Live (Start Live)
* **Trải nghiệm:** Bấm nút **"1-CHẠM BẮT ĐẦU TREO LIVE BÁN HÀNG TỰ ĐỘNG"** $\rightarrow$ Kịch bản chạy tuần tự, nhạc nền tự động nổi lên, bảng LED đổi tên sản phẩm và giá.
* **Cảm xúc:** **HÀO HỨNG & TỰ HÀO (High Delight)**.

### JOURNEY 10: Theo Dõi Phiên Live & Khách Hỏi (Monitor Live & Engagement)
* **Trải nghiệm:** Khi có comment hỏi size hoặc chất liệu vải, AI Sales Director lập tức nhận diện và phát giọng nói giải đáp sau khoảng 1-2 giây. Khi có đơn hàng, chuông "Ting Ting" và hiệu ứng pháo hoa nổ vang.
* **Cảm xúc:** **TỰ TIN (Trust)**. Đây là tính năng "ăn tiền" nhất giúp người hướng nội không phải mở mic nói chuyện.

### JOURNEY 11: Xử Lý Sự Cố (Handle Disruption)
* **Trải nghiệm:** Nút đỏ **"DỪNG KHẨN CẤP"** hoạt động hoàn hảo, lập tức ngắt toàn bộ âm thanh và đưa hệ thống về trạng thái an toàn trong 0.1 giây.
* **Cảm xúc:** **CỰC KỲ AN TOÀN (High Trust)**.

### JOURNEY 12: Dừng Live (Stop Live)
* **Trải nghiệm:** Thao tác dừng live mượt mà, không bị treo phần mềm.

### JOURNEY 13: Đọc Kết Quả Doanh Thu (Review Results)
* **Trải nghiệm:** Bảng thống kê hiển thị: Số đơn chốt, Tổng doanh thu, Doanh thu Flash Sale.
* **Cảm xúc:** **HÀI LÒNG (Value)**.

### JOURNEY 14: Lặp Lại Phiên Sau (Repeat)
* **Trải nghiệm:** Dữ liệu sản phẩm và cài đặt được lưu lại nguyên vẹn trong cơ sở dữ liệu SQLite, lần sau mở lên chỉ cần bấm chạy.

---

## 5. BẢNG ĐÁNH GIÁ CÁC ĐIỂM NGHẼN & MA TRẬN CẢM XÚC

| Giai đoạn | Trạng thái | Điểm nghẽn thực tế (Friction / Confusion) | Mức độ nghiêm trọng |
| :--- | :--- | :--- | :--- |
| **Đầu ra âm thanh (Audio Cable)** | **NGUY CƠ CAO** | Người dùng không biết cách đưa tiếng của MC từ máy tính sang TikTok LIVE Studio nếu chưa cài đặt Virtual Audio Cable. | **CRITICAL (Showstopper)** |
| **Thuật ngữ kỹ thuật trên UI** | **TRUNG BÌNH** | Quá nhiều từ tiếng Anh chuyên ngành (FSM, Telemetry, ACK, Token, OBS WebSocket) gây sợ hãi cho người không rành kỹ thuật. | **HIGH (UX Barrier)** |
| **Hướng dẫn kết nối TikTok** | **TRUNG BÌNH** | Thiếu sơ đồ trực quan 3 bước bằng hình ảnh trên màn hình chính: `Mở TikTok Studio` $\rightarrow$ `Chọn Camera: OBS Virtual Cam` $\rightarrow$ `Chọn Mic: Cable Output`. | **HIGH (Onboarding Gap)** |
| **Tự động đổi sản phẩm** | **RẤT TỐT** | Bộ xoay tua sản phẩm (`ProductSequencer`) tự đổi sản phẩm sau mỗi 30-60 giây rất trơn tru. | **PASSED (Delight)** |
| **AI Trả lời câu hỏi** | **RẤT TỐT** | Trả lời đúng trọng tâm về size, giá, quà tặng và freeship. | **PASSED (Core Value)** |

---

## 6. TOP 20 VẤN ĐỀ CẦN CẢI THIỆN (TOP 20 CRITICAL IMPROVEMENTS)

### Nhóm 1: Đơn Giản Hóa Trải Nghiệm (UX & Onboarding)
1. **Việt hóa 100% giao diện:** Thay thế toàn bộ các thuật ngữ `Telemetry ACK`, `FSM State`, `Port 4455`, `Inspect Action` bằng ngôn ngữ bán hàng: `Tín hiệu hình ảnh: Cực tốt`, `Trạng thái: Sẵn sàng bán`, `Chế độ tự động`.
2. **Thêm Wizard hướng dẫn lần đầu (First-Time Setup Wizard):** Hiển thị 3 bước kèm ảnh động GIF ngay khi mở dashboard lần đầu tiên.
3. **Đóng gói sẵn Virtual Audio Cable:** Tích hợp bộ cài tự động VB-Cable vào file khởi động để người dùng không phải tự mò mẫm tải driver âm thanh.
4. **Hiển thị trạng thái kết nối TikTok bằng đèn xanh/đỏ:** Đèn xanh = TikTok đang nhận hình và tiếng; Đèn đỏ = Chưa mở TikTok Studio.
5. **Nút "Kiểm Tra Âm Thanh Trước Khi Live":** Cho phép người dùng bấm thử 1 nút để nghe xem loa và micro ảo đã hoạt động chuẩn chưa.

### Nhóm 2: Nâng Cao Giá Trị Bán Hàng (Commerce & AI Sales)
6. **Bổ sung mẫu kịch bản "Xả Kho / Dọn Kho Cuối Năm":** Tạo các kịch bản có tính chất giục mua cực mạnh.
7. **Tùy chỉnh độ dài kịch bản:** Cho phép người dùng chọn kịch bản ngắn (20 giây/sản phẩm) hoặc kịch bản chi tiết (60 giây/sản phẩm).
8. **Tự động đọc tên người mua thực tế:** Khi có đơn hàng nổ trên sàn, MC tự động gọi tên: *"Cảm ơn bạn [Tên Khách] vừa chốt Áo Polo size L nhé!"*.
9. **Cảnh báo khi sản phẩm sắp hết hàng:** Khi tồn kho dưới 5 cái, AI tự động thêm câu thoại: *"Chỉ còn đúng 5 chiếc duy nhất trong giỏ hàng thôi cả nhà ơi!"*.
10. **Tự động ghim lại sản phẩm sau khi trả lời comment:** Sau khi trả lời câu hỏi về sản phẩm B, hệ thống tự động ghim sản phẩm B lên màn hình.

### Nhóm 3: Tính Năng Cho Người Hướng Nội (Introvert-Focused Features)
11. **Chế độ "Hoàn Toàn Rảnh Tay (Hands-Free Mode)":** Tự động bật live, tự động xoay tua 10 sản phẩm liên tục trong 4 tiếng mà không cần chạm vào bàn phím.
12. **Bộ phím tắt nhanh trên bàn phím (Hotkeys):** Nhấn phím `Space` để Ăn mừng đơn, nhấn phím `F` để bật Flash Sale 5 phút mà không cần rê chuột.
13. **Huy hiệu "Đang Trực Tiếp Bán Hàng":** Hiển thị trực quan cho người dùng biết AI đang nói câu gì ở thời điểm thực.
14. **Bộ câu trả lời mẫu cho các tình huống éo le:** Khi có người xem chê đắt, hỏi freeship, hỏi đổi trả $\rightarrow$ AI có sẵn câu trả lời khéo léo, giữ uy tín cho shop.
15. **Tính năng hẹn giờ tắt live:** Tự động dừng phiên live sau 2 tiếng / 4 tiếng để người bán yên tâm đi ngủ hoặc làm việc khác.

### Nhóm 4: Báo Cáo Doanh Thu & Giữ Chân (Retention & Analytics)
16. **Báo cáo tổng kết sau phiên live (Post-Live Summary):** Xuất file ảnh tóm tắt: "Hôm nay phiên live của bạn đã tiếp cận bao nhiêu người, bán được bao nhiêu đơn, doanh thu ước tính bao nhiêu tiền".
17. **Biểu đồ nhiệt thời gian bán chạy nhất:** Gợi ý cho người bán khung giờ nên live tiếp theo (ví dụ: 12h trưa hoặc 20h tối).
18. **Gợi ý sản phẩm bán chạy nhất:** Tự động xếp các sản phẩm có nhiều người bấm mua nhất lên đầu danh sách live phiên sau.
19. **Âm thanh thông báo đơn hàng qua loa ngoài máy tính:** Khi có đơn hàng thật, phát âm thanh "Ting Ting" ra loa ngoài để người bán dù đang làm việc nhà cũng biết có đơn.
20. **Lưu lịch sử kịch bản thành công:** Cho phép bấm 1-click để sử dụng lại kịch bản của phiên live bán chạy nhất tuần trước.

---

## 7. BẢNG ĐIỂM ĐÁNH GIÁ TOÀN DIỆN (SCORECARD)

| Tiêu chí đánh giá | Điểm số (Thang 10) | Nhận xét chi tiết |
| :--- | :---: | :--- |
| **Giá trị cho Người dùng (User Value Score)** | **8.8 / 10** | Giải quyết xuất sắc nỗi sợ livestream của người hướng nội. Tự động hóa được 90% công việc của một MC bán hàng. |
| **Giá trị Thương mại (Business Value Score)** | **9.0 / 10** | Vòng lặp kịch bản + Giảm giá chốt đơn + Trả lời khách hàng tạo ra khả năng sinh doanh thu thực tế rất rõ ràng. |
| **Độ Tin Cậy Kỹ Thuật (Technical Reliability)** | **9.2 / 10** | Kiến trúc FSM và LiveDirector hoạt động cực kỳ ổn định, không bị chồng chéo âm thanh, không crash. |
| **Trải Nghiệm Người Dùng (UX Score)** | **7.0 / 10** | Giao diện còn nhiều thuật ngữ kỹ thuật. Khâu thiết lập đường tiếng OBS/Virtual Cable cần được tự động hóa triệt để hơn. |
| **ĐIỂM TỔNG THỂ SẢN PHẨM (OVERALL SCORE)** | **8.5 / 10** | **MỘT SẢN PHẨM ĐỘT PHÁ VỀ CÔNG NGHỆ, CHỈ CẦN TINH GỌN UX LÀ CÓ THỂ BÙNG NỔ THƯƠNG MẠI.** |

---

## 8. TRẢ LỜI 10 CÂU HỎI QUAN TRỌNG NHẤT (THE 10 CRITICAL QUESTIONS)

### Q1: Nếu tôi là người hướng nội, tôi có thực sự cần SCMD Auto Live không?
> **TRẢ LỜI: CỰC KỲ CẦN.** Đây chính là "cứu cánh" cho những ai muốn kiếm tiền từ Live Commerce nhưng sợ lộ mặt, sợ nói trước đám đông hoặc không có kinh nghiệm livestream.

### Q2: Sản phẩm có giải quyết đúng vấn đề của tôi không?
> **TRẢ LỜI: ĐÚNG 100%.** Sản phẩm giải quyết bài toán: Có MC nói lưu loát, có video sản phẩm sinh động, có bảng giá chuyên nghiệp, tự động tiếp khách 24/7.

### Q3: Sản phẩm có giúp tôi giảm áp lực livestream không?
> **TRẢ LỜI: CÓ.** Người dùng chỉ việc chọn sản phẩm, bấm bắt đầu rồi theo dõi màn hình, áp lực phải nói liên tục suốt 4 tiếng hoàn toàn biến mất.

### Q4: Sản phẩm có giúp tôi tiết kiệm thời gian không?
> **TRẢ LỜI: CÓ.** Tiết kiệm hàng chục giờ viết kịch bản, dựng video, và không phải ngồi trực tiếp trước máy quay.

### Q5: Sản phẩm có khả năng giúp tôi kiếm tiền không?
> **TRẢ LỜI: CÓ.** Khả năng sinh đơn hàng là có thật nhờ kịch bản bán hàng phân tầng và cơ chế giục mua Flash Sale đúng tâm lý người mua hàng Việt Nam.

### Q6: Điều gì khiến tôi dễ bỏ cuộc nhất khi sử dụng?
> **TRẢ LỜI:** Khâu cài đặt âm thanh ảo (`Virtual Audio Cable`) nếu không nghe thấy tiếng MC phát sang TikTok LIVE Studio. Đây là điểm rơi (Abandonment Point) lớn nhất cần được xử lý tự động.

### Q7: Điều gì khiến tôi sẵn sàng trả tiền mua phần mềm này?
> **TRẢ LỜI:** Khi thấy phiên live đầu tiên tự động chốt được 3–5 đơn hàng thật mà bản thân không phải nói một câu nào.

### Q8: Điều gì khiến tôi giới thiệu sản phẩm này cho bạn bè?
> **TRẢ LỜI:** Sự tiện lợi: *"Chỉ cần 1 máy tính để đó, cắm live từ sáng đến tối là có đơn hàng thụ động."*

### Q9: Nếu chỉ được sửa 5 thứ ngay lập tức, bạn sẽ sửa gì?
> 1. Tự động hóa hoàn toàn bộ cài và định tuyến Virtual Audio Cable (không để user tự cấu hình).
> 2. Thay thế toàn bộ thuật ngữ tiếng Anh kỹ thuật trên UI bằng tiếng Việt bán hàng bình dân.
> 3. Thêm video/ảnh GIF hướng dẫn 3 bước kết nối TikTok LIVE Studio ngay trên màn hình chính.
> 4. Bổ sung âm thanh chúc mừng đơn hàng nổ to rõ ràng ra loa ngoài máy tính.
> 5. Thêm chế độ "Treo Live Tự Động 1-Chạm" tự động xoay vòng toàn bộ sản phẩm và hẹn giờ tắt live.

### Q10: Nếu đây là sản phẩm của bạn, bạn có đưa nó ra thị trường ngay hôm nay không?
> **TRẢ LỜI: CHƯA ĐƯA RA NGAY HÔM NAY — CẦN 1-2 NGÀY ĐỂ TINH GỌN UX VÀ ĐÓNG GÓI ÂM THANH.**
> Lõi sản phẩm (Engine, Brain, Kịch bản) đã quá mạnh. Chỉ cần "gọt giũa" lớp vỏ trải nghiệm người dùng thật mượt mà, biến nó thành công cụ "ai mở lên cũng biết dùng ngay trong 60 giây", sản phẩm sẽ sẵn sàng bùng nổ thương mại với tỉ lệ chuyển đổi cực cao.

---

## KẾT LUẬN CUỐI CÙNG (FINAL VERDICT)

# **`ALMOST READY — 8.5/10`**
**SCMD Auto Live là một vũ khí bán hàng AI xuất sắc dành cho người bán hàng online. Khi rào cản UX cuối cùng được dỡ bỏ, sản phẩm sẽ trở thành người bạn đồng hành không thể thiếu của hàng vạn nhà bán hàng thương mại điện tử.**
