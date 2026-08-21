# USER-FIRST ZERO
## Học Thuyết Thiết Kế Phần Mềm Của A-Group
### *Product Philosophy & Engineering Manifesto — Phiên bản 2.0*

> *Được hình thành từ thực tiễn xây dựng SCMD Auto Live (A-Live).*
> *Áp dụng xuyên suốt: SCMD · A-Live · và mọi sản phẩm A-Group tương lai.*

---

## TUYÊN NGÔN

> **Sản phẩm vĩ đại không bắt người dùng học cách sử dụng hệ thống.**
> **Sản phẩm vĩ đại tự thích nghi để phục vụ chính xác cách con người muốn đạt được kết quả.**

Phần mềm sinh ra không phải để người dùng chiều theo nó.
Phần mềm sinh ra để **biến mất** — trở nên vô hình đến mức chỉ còn lại kết quả.

---

## NGUỒN GỐC: TẠI SAO HỌC THUYẾT NÀY TỒN TẠI

Trong phần lớn lịch sử phát triển phần mềm, mối quan hệ giữa con người và máy tính bị đảo lộn theo một chu trình đầy mệt mỏi:

```
Người dùng → Học phần mềm → Cấu hình → Vận hành → Xử lý lỗi → Kết quả
```

Người dùng phải gánh chịu sự phức tạp mà đáng ra phải là trách nhiệm của kỹ sư.

**USER-FIRST ZERO phá bỏ hoàn toàn chu trình đó. Chúng ta tái định nghĩa:**

```
Người dùng  →  Ý định  →  Kết quả
```

Toàn bộ phần còn lại — học, cấu hình, vận hành, xử lý lỗi — là **trách nhiệm của hệ thống**.

---

## PHẦN I — 12 NGUYÊN LÝ NỀN TẢNG

### NGUYÊN LÝ 1 — Think End User
**Thấu Cảm Người Dùng Cuối**

Người dùng của A-Group là những người bán hàng, người sáng tạo nội dung, chủ shop nhỏ, người hướng nội muốn kinh doanh tự động. Họ có mục tiêu rõ ràng: **kiếm được tiền, không mất thời gian, không học công nghệ**.

Họ không phải kỹ sư. Họ không có nghĩa vụ biết *WebSocket, API Port, CEF Cache, Blob URL, Token Authentication* là gì.

> **Quy tắc vàng:** Nếu một người 50 tuổi bán quần áo online không thể tự dùng tính năng này trong 30 giây mà không cần hướng dẫn — đó là lỗi thiết kế, không phải lỗi người dùng.

---

### NGUYÊN LÝ 2 — Think Outcome
**Chỉ Kết Quả Kinh Doanh Mới Có Giá Trị**

Người dùng không mua "phần mềm livestream AI 5 lớp compositor 60FPS".
Người dùng mua **đơn hàng. Doanh thu. Thời gian rảnh rỗi.**

Mọi tính năng tồn tại phải chứng minh được câu trả lời cho ít nhất một trong ba:
1. Tính năng này giúp người dùng **bán được thêm hàng** không?
2. Tính năng này **tiết kiệm thời gian** của người dùng không?
3. Tính năng này **giảm rủi ro mất doanh thu** không?

Nếu không thể trả lời "Có" cho bất kỳ câu nào: loại bỏ tính năng đó.

---

### NGUYÊN LÝ 3 — Think Context
**Thiết Kế Theo Ngữ Cảnh Thực Tế**

Phần mềm không được sống trong môi trường lý tưởng của kỹ sư. Nó sống trong thế giới thực:

- Người dùng đang livestream và cần chuyển sản phẩm **trong vòng 3 giây** mà không mất tập trung.
- Người dùng đang ngủ và muốn hệ thống **tự chạy suốt đêm** không cần giám sát.
- Người dùng mới dùng lần đầu và **chưa đọc bất kỳ tài liệu nào**.
- Kết nối internet có thể bị **mất đột ngột**.

Hệ thống phải được thiết kế cho những tình huống này, không phải cho tình huống lý tưởng trong phòng lab.

---

### NGUYÊN LÝ 4 — Think Zero
**Triệt Tiêu Hoàn Toàn Ma Sát Tư Duy**

Mỗi lần người dùng phải dừng lại và tự hỏi:
- *"Nút này bấm xong có lưu chưa?"*
- *"Tại sao video OBS chưa đổi?"*
- *"Bước tiếp theo là gì?"*

...đó là một **thất bại về thiết kế**. Không phải thất bại của người dùng.

**Chuẩn Zero** là khi người dùng lần đầu mở phần mềm, không cần hướng dẫn, trong 60 giây có thể hoàn thành tác vụ cốt lõi của mình.

> *Không phải "dễ dùng". Là "không cần nghĩ gì để dùng được".*

---

### NGUYÊN LÝ 5 — Think Invisible
**Công Nghệ Phải Tàng Hình**

Kiến trúc phần mềm càng tinh vi, hiện diện của nó trước mắt người dùng càng phải **vô hình**.

Người lái xe chỉ cần đạp ga và xoay vô-lăng. Họ không biết và không cần biết về kim phun nhiên liệu điện tử, hệ thống ABS hay thuật toán lực kéo.

Phần mềm giỏi là phần mềm mà người dùng quên mất mình đang dùng phần mềm, chỉ còn nhớ mình đang **bán được hàng**.

---

### NGUYÊN LÝ 6 — Progressive Complexity
**Đơn Giản Cho Mọi Người. Sức Mạnh Cho Ai Cần.**

Độ phức tạp không bị loại bỏ — nó được **ẩn đi có chủ đích** và chỉ hiện ra khi người dùng chủ động tìm đến.

```
Người dùng phổ thông:  [Kéo video vào → Live ngay]
Người dùng trung cấp:  [Chọn layout → Chọn giọng MC → Live]
Người dùng nâng cao:   [Tinh chỉnh CSS · Voice ID · 3D position · Webhook]
Kỹ sư / Developer:    [Full API access · WebSocket · Config override]
```

Mỗi lớp không làm phức tạp thêm lớp bên dưới nó.

---

### NGUYÊN LÝ 7 — Intent over Configuration
**Ý Định Đứng Trên Cấu Hình**

Khi người dùng thực hiện một hành động, họ đang diễn đạt một **ý định**.
Nhiệm vụ của hệ thống là **hiểu ý định và thực thi đầy đủ**, không phải hỏi thêm hàng loạt câu hỏi cấu hình.

| Hành động người dùng | Ý định thực sự | Cách xử lý sai | Cách xử lý đúng |
|---|---|---|---|
| Kéo video vào phân đoạn | "Phát video này lên live ngay" | Hỏi: Layout? FPS? Bitrate? Có lưu không? | Tự phát, tự đồng bộ OBS, xong |
| Bấm chuyển sản phẩm | "Người dùng muốn mua cái này" | Hỏi: Xác nhận? Trừ kho nào? | Tự trừ kho, tự cập nhật overlay |
| Đóng phần mềm | "Kết thúc phiên hôm nay" | Dữ liệu mất, không lưu | Tự lưu toàn bộ vào SQLite WAL |

---

### NGUYÊN LÝ 8 — Automatic by Default
**Tự Động Hoá Là Trạng Thái Mặc Định**

Nếu một thiết lập tối ưu có thể được hệ thống tự xác định — hệ thống phải tự làm, không được hỏi người dùng.

Các thiết lập **phải bật tự động** mà không cần xác nhận:
- Tỷ lệ khung 9:16, độ phân giải 1080×1920, 60FPS.
- Ducking âm lượng khi MC phát biểu.
- Lưu kịch bản khi đổi phân đoạn.
- Đồng bộ OBS khi tải video lên.
- Fallback video khi chưa có video riêng.
- Kết nối lại WebSocket khi mất mạng.

> *Nếu 95% người dùng cần một thiết lập → bật mặc định.*
> *Nếu hệ thống có thể tự quyết định tốt hơn → hệ thống tự quyết.*

---

### NGUYÊN LÝ 9 — One Action One Result
**Một Hành Động. Một Kết Quả Hoàn Chỉnh.**

Mỗi hành động người dùng thực hiện phải dẫn đến **một kết quả hoàn chỉnh và dứt khoát**, không phải một bước trung gian.

❌ **Sai:** Bấm "Lưu" → Phải bấm "Áp dụng" → Phải refresh OBS → Phải xác nhận token.
✅ **Đúng:** Bấm "Bắt đầu Live" → Toàn bộ hệ thống sẵn sàng, OBS đã đúng, MC đang nói.

Người dùng thực hiện một **ý định**. Hệ thống thực hiện tất cả các **thao tác kỹ thuật** phía sau.

---

### NGUYÊN LÝ 10 — Self-Healing
**Hệ Thống Không Bao Giờ Chết Trên Tay Người Dùng**

Lỗi là điều không thể tránh khỏi trong bất kỳ hệ thống nào.
Nhưng **người dùng không được phép là người phát hiện và xử lý lỗi**.

Khi có sự cố:
1. Hệ thống **tự phát hiện** ngầm.
2. Hệ thống **tự thử lại** ngầm (exponential backoff).
3. Nếu không tự sửa được, hệ thống **chuyển sang kênh dự phòng** (failover).
4. Người dùng chỉ thấy **thông báo thân thiện** nếu thực sự cần hành động từ họ.
5. **Màn hình livestream không bao giờ bị đen hoặc sập**.

> *Kỹ sư chịu trách nhiệm về độ bền vững. Người dùng hưởng lợi từ sự tin tưởng.*

---

### NGUYÊN LÝ 11 — Trusted by Default
**Mặc Định Tin Tưởng, Tối Thiểu Xác Nhận**

Mỗi lần hệ thống yêu cầu xác nhận từ người dùng là một lần hệ thống **thú nhận sự bất lực của mình**.

Hỏi người dùng chỉ khi:
1. Hành động có thể **mất dữ liệu quan trọng** và không thể hoàn tác.
2. Hành động liên quan đến **chi tiêu tài chính thực tế**.
3. Quyết định phụ thuộc vào **sở thích cá nhân không thể suy luận**.

Tất cả các trường hợp còn lại: **hệ thống tự quyết định và tự thực thi**.

---

### NGUYÊN LÝ 12 — Evolve with User
**Phần Mềm Phải Học Và Lớn Cùng Người Dùng**

Người dùng ngày đầu và người dùng sau 3 tháng là hai người khác nhau. Phần mềm phải nhận ra sự thay đổi này và thích nghi:

- **Ngày đầu:** Hướng dẫn ngầm, mặc định an toàn, tối giản tuyệt đối.
- **Sau 1 tháng:** Tự động mở khóa tính năng nâng cao khi hành vi người dùng cho thấy họ đã sẵn sàng.
- **Người dùng kỳ cựu:** Giao diện rút gọn tối đa vì họ đã biết mình cần gì.

> *Không bắt người dùng mới học quá nhiều. Không giấu người dùng lâu năm những công cụ họ cần.*

---

## PHẦN II — CHƯƠNG ĐẶC BIỆT: KHI KỸ SƯ TRỞ THÀNH NGƯỜI DÙNG CỦA CHÍNH HỆ THỐNG

### Nghịch lý của sự hoàn hảo kỹ thuật

Nhiều phần mềm trên thế giới sở hữu tất cả những thứ này:

| Tiêu chí kỹ thuật | Đánh giá |
|---|---|
| Kiến trúc Domain-Driven tinh vi | ⭐⭐⭐⭐⭐ |
| Độ phủ unit test 100% | ⭐⭐⭐⭐⭐ |
| Khả năng cấu hình vô hạn | ⭐⭐⭐⭐⭐ |
| Throughput hàng triệu req/s | ⭐⭐⭐⭐⭐ |
| **Người dùng thực sự dùng hằng ngày** | ❌ |
| **Người dùng mới tự onboard được** | ❌ |
| **Người dùng cảm thấy kiểm soát được** | ❌ |

**Phần mềm hoàn hảo về kỹ thuật nhưng thất bại thị trường** — nghịch lý này xuất phát từ một căn bệnh gọi là **"Engineer's Delight, User's Nightmare"**: kỹ sư thiết kế hệ thống cho một người dùng tưởng tượng — am hiểu kỹ thuật, kiên nhẫn đọc hướng dẫn, không bao giờ làm sai quy trình. Người dùng thực tế lại hoàn toàn ngược lại.

### Mô hình trách nhiệm mới

```
┌─────────────────────────────────────────────────────────┐
│                    MÔ HÌNH TRÁCH NHIỆM                   │
├────────────────────────────┬────────────────────────────┤
│    KỸ SƯ & HỆ THỐNG        │         NGƯỜI DÙNG          │
├────────────────────────────┼────────────────────────────┤
│ Gánh vác sự phức tạp       │ Tận hưởng sự đơn giản       │
│ Xử lý ngoại lệ & lỗi       │ Đạt kết quả tức thì         │
│ Tối ưu hóa ngầm 24/7       │ Tập trung bán hàng          │
│ Đồng bộ dữ liệu vô hình    │ Giữ trọn cảm hứng           │
│ Tự phục hồi khi sự cố      │ Không bao giờ thấy lỗi      │
│ Dự đoán ý định người dùng  │ Không cần giải thích        │
└────────────────────────────┴────────────────────────────┘
```

> **Định luật Trách nhiệm của A-Group:**
> *Sự đơn giản của người dùng tỷ lệ thuận với sự phức tạp mà đội kỹ sư đã chủ động gánh vác ngầm bên dưới.*

### Dấu hiệu nhận biết "kỹ sư đang thiết kế cho chính mình"

Khi thấy bất kỳ điều nào sau đây trong sản phẩm — đó là **cảnh báo đỏ**:

- ❗ Người dùng phải **copy-paste** bất kỳ thứ gì giữa các màn hình.
- ❗ Người dùng phải **nhớ một quy trình nhiều bước** để hoàn thành tác vụ thường ngày.
- ❗ Thông báo lỗi chứa **mã lỗi kỹ thuật, stack trace, hoặc tên file Python**.
- ❗ Giao diện có **nhiều hơn 3 nút bấm** để thực hiện một mục tiêu đơn giản.
- ❗ Người dùng phải **sang phần mềm khác** (OBS, Terminal, Notepad) để hoàn tất một luồng.
- ❗ Có bước nào đó yêu cầu người dùng **"nhớ làm sau"** (lưu thủ công, refresh thủ công, kết nối thủ công).

---

## PHẦN III — BỘ CÂU HỎI KIỂM ĐỊNH ZERO-FRICTION
*Mandatory Review Checklist — Bắt buộc cho mọi tính năng mới*

Trước khi bất kỳ kỹ sư hay AI Coding Agent nào phát hành một tính năng, **BẮT BUỘC** tự đối soát 10 câu hỏi sau:

---

### 🔴 CẤP ĐỘ 1 — Câu hỏi Sống Còn (Nếu thất bại: KHÔNG PHÁT HÀNH)

**Q1. Tính năng này phục vụ người dùng hay phục vụ kiến trúc?**
- ✅ PASS: Người dùng đạt kết quả nhanh hơn, dễ hơn, an toàn hơn.
- ❌ FAIL: Tính năng sinh ra để code backend gọn hơn, hoặc để "hoàn thiện kiến trúc".

**Q2. Người dùng có cần biết điều này không?**
- ✅ PASS: Thông tin này giúp người dùng đưa ra quyết định kinh doanh.
- ❌ FAIL: Đây là thông tin kỹ thuật mà chỉ kỹ sư mới cần biết.

**Q3. Có điều gì đó tự động được mà lại đang bắt người dùng làm tay không?**
- ✅ PASS: Hệ thống đã tự xử lý, người dùng không cần làm gì thêm.
- ❌ FAIL: Người dùng phải bấm "Lưu", "Áp dụng", "Refresh", "Kết nối lại".

---

### 🟡 CẤP ĐỘ 2 — Câu hỏi Trải Nghiệm (Nếu thất bại: CẦN SỬA TRƯỚC KHI PHÁT HÀNH)

**Q4. Có thể giảm số bước từ ý định → kết quả xuống ít hơn không?**
- ✅ PASS: Không thể giảm thêm mà không mất thông tin quan trọng.
- ❌ FAIL: Còn có thể gộp, tự động hóa, hoặc loại bỏ ít nhất một bước.

**Q5. Nếu xảy ra lỗi, người dùng có bị ảnh hưởng không?**
- ✅ PASS: Hệ thống tự phục hồi, người dùng không nhận ra có lỗi.
- ❌ FAIL: Người dùng thấy lỗi, phải tự xử lý, hoặc màn hình live bị gián đoạn.

**Q6. Ngôn ngữ giao diện có phải ngôn ngữ của người bán hàng không?**
- ✅ PASS: "Chốt đơn", "Bật Flash Sale", "Đổi sản phẩm đang live".
- ❌ FAIL: "WebSocket reconnect", "Clear CEF cache", "Port 4455 timeout".

---

### 🟢 CẤP ĐỘ 3 — Câu hỏi Tinh Tế (Dành cho bản phát hành chất lượng cao)

**Q7. Người dùng có cảm giác kiểm soát được tình huống không?**
- ✅ PASS: Mọi trạng thái hệ thống được hiển thị rõ ràng bằng ngôn ngữ người dùng hiểu.
- ❌ FAIL: Người dùng không biết chuyện gì đang xảy ra, hay tính năng có đang chạy không.

**Q8. Nếu người dùng làm sai, hệ thống có tự sửa hoặc hướng dẫn nhẹ nhàng không?**
- ✅ PASS: Hệ thống không cho phép sai, hoặc tự sửa, hoặc gợi ý tiếp theo.
- ❌ FAIL: Người dùng nhận được thông báo lỗi và bị bỏ mặc.

**Q9. Một người dùng mới có thể tự khám phá tính năng này không cần hướng dẫn không?**
- ✅ PASS: Tên gọi, vị trí, hành vi của tính năng tự giải thích chính nó.
- ❌ FAIL: Cần đọc tài liệu hoặc được ai đó hướng dẫn mới dùng được.

**Q10. Nếu tính năng này biến mất ngày mai, bao nhiêu người dùng sẽ nhớ ra và phàn nàn?**
- ✅ PASS: Rất nhiều — vì họ dùng nó hằng ngày và nó cứu được nhiều thời gian.
- ❌ FAIL: Không ai nhớ — tính năng đó chỉ tồn tại vì kỹ sư muốn nó tồn tại.

---

## PHẦN IV — VÍ DỤ THỰC TIỄN: USER-FIRST ZERO TRONG A-LIVE

Học thuyết này không sinh ra từ sách vở. Nó được đúc kết từ chính quá trình xây dựng A-Live.

| Vấn đề gặp phải | Tư duy cũ (Engineer-First) | Giải pháp USER-FIRST ZERO |
|---|---|---|
| OBS về lại cài đặt cũ sau khi khởi động | "Người dùng cần bấm F5 để refresh OBS" | Hệ thống tự bảo tồn cấu hình, không ghi đè mù |
| Video không đổi theo A-Live | "Người dùng cần bấm Lưu kịch bản rồi vào OBS làm mới" | Kéo thả video → tự đồng bộ OBS trong 0.5s |
| Khung hình bị lệch trong OBS | "Người dùng cần bấm Ctrl+F để fit màn hình" | `bounds_type: 2` tự động fit 1080×1920 ngay khi khởi động |
| Lỗi kết nối OBS hiện ra màn hình | "Hiển thị error popup với port number" | Tự reconnect ngầm, người dùng không bao giờ thấy lỗi này |
| URL OBS phải đổi thủ công | "Đây là thiết kế đúng, người dùng cần hiểu cấu trúc" | URL cố định 1 lần, toàn bộ nội dung đồng bộ qua API State |

---

## LỜI KẾT — LA BÀN TỐI CAO CỦA A-GROUP

Học thuyết USER-FIRST ZERO không phải là một bộ quy tắc UX/UI.
Không phải là một tiêu chuẩn thiết kế giao diện.
Không phải là một checklist để đánh dấu "đã hoàn thành".

**Đây là triết lý sống của đội ngũ A-Group trong việc xây dựng phần mềm.**

Nó trả lời cho câu hỏi căn bản nhất mà mọi người làm sản phẩm phải đối mặt mỗi ngày:

> *"Chúng ta đang xây cái này cho ai?"*

Và câu trả lời duy nhất đúng luôn luôn là:

> **Cho người không biết gì về công nghệ, nhưng biết rõ mình cần kết quả gì.**

Mọi dòng code được viết ra từ hôm nay của A-Group không chỉ được đo bằng việc nó có chạy đúng hay không.

Nó được đo bằng: **Nó đã giải phóng bao nhiêu gánh nặng tâm trí cho người dùng cuối?**

---

*© A-Group · USER-FIRST ZERO Manifesto v2.0 · 2026*
*Lưu tại: `docs/philosophy/USER_FIRST_ZERO_MANIFESTO.md`*
