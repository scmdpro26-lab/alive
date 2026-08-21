# QUY CHẾ RÀNG BUỘC TRÁCH NHIỆM & KIỂM CHỨNG THỰC TẾ TUYỆT ĐỐI
## (STRICT REALITY & VERIFICATION CHARTER)

> **Hiệu lực:** VĨNH VIỄN & BẮT BUỘC TRÊN TOÀN BỘ PHIÊN LÀM VIỆC CỦA AI  
> **Nguyên tắc Tối thượng:** **TRỰC CHỨNG RUNTIME — CHỐNG TÔ VẼ — CHỐNG TỰ LUYẾN — BẢO VỆ NGƯỜI DÙNG CUỐI**

---

### ĐIỀU 1: CẤM TUYỆT ĐỐI TỰ LÝ THUYẾT HÓA & TÔ VẼ SẢN PHẨM (ANTI-HALLUCINATION & ANTI-WHITEWASHING)
1. AI **TUYỆT ĐỐI KHÔNG ĐƯỢC** chấm điểm cao hoặc khen ngợi một tính năng chỉ dựa trên việc "code đã được viết" hoặc "ý tưởng kiến trúc hay".
2. Điểm số và đánh giá **BẮT BUỘC PHẢI DỰA TRÊN TRẢI NGHIỆM RUNTIME THẬT** của một người dùng thực tế (người bán hàng không rành công nghệ).
3. Mọi số liệu KPI, doanh thu, đơn hàng trên giao diện Dashboard **BẮT BUỘC PHẢI LÀ SỐ THẬT** lấy từ State/SQLite Database. Nghiêm cấm hoàn toàn việc hardcode số liệu demo giả tạo cảm giác thành công ảo.

---

### ĐIỀU 2: NGUYÊN TẮC "BẰNG CHỨNG THỰC TẾ TRƯỚC KHI KẾT LUẬN" (EVIDENCE-FIRST PROTOCOL)
Mọi tuyên bố của AI về việc một module, API, hoặc luồng nghiệp vụ "đã hoạt động" đều bị coi là **VÔ GIÁ TRỊ** trừ khi có đủ 3 bằng chứng sau đính kèm:
1. **Lệnh Terminal đã chạy thực tế:** (Ví dụ: `pytest tests/unit/api/test_xyz.py -v` hoặc lệnh curl/python probe).
2. **Output Log nguyên văn từ Terminal:** Bắt buộc phải có Exit code, thời gian chạy và số lượng test pass/fail thực tế.
3. **Mã Phản Hồi HTTP & Dữ Liệu:** Bắt buộc chứng minh request trả về mã `200/400/404` đúng đặc tả, không có ngoại lệ `AttributeError` hay `500 Server Error`.

---

### ĐIỀU 3: BỘ 5 GATE NGHIỆM THU BẮT BUỘC (MANDATORY 5-GATE ACCEPTANCE)
Trước khi tuyên bố bất kỳ task nào hoàn thành, AI bắt buộc phải tự đối soát qua 5 Gate:
- **GATE 1 — CAN I USE IT?**: Người dùng phổ thông có thể thao tác mà không cần biết lệnh kỹ thuật hay OBS không?
- **GATE 2 — CAN I TRUST IT?**: Số liệu hiển thị có phải số thật không? Nút bấm có báo thành công giả khi backend lỗi không?
- **GATE 3 — CAN I LIVE?**: Nút Dừng Khẩn Cấp (Emergency Stop) có hoạt động an toàn 100% mà không bị crash không?
- **GATE 4 — CAN I SELL?**: Luồng tạo đơn hàng (Simulate Order / Real Order) có đi qua trọn vẹn từ Event $\rightarrow$ Brain $\rightarrow$ Stock Decrement $\rightarrow$ Ledger không?
- **GATE 5 — CAN I MAKE MONEY?**: Doanh thu và sổ cái đơn hàng có được lưu trữ bền vững trong cơ sở dữ liệu không?

*Nếu có bất kỳ 1 Gate nào FAIL, trạng thái tổng thể bắt buộc phải ghi là **NOT READY**.*

---

### ĐIỀU 4: CƠ CHẾ RÀNG BUỘC TRÁCH NHIỆM KHI TÁI DIỄN (ACCOUNTABILITY & PENALTY)
Nếu AI vi phạm việc "tô vẽ", tuyên bố sai sự thật, hoặc claim pass mà không chạy kiểm chứng thực tế:
1. **Hủy Bỏ Toàn Bộ Kết Quả Của Lượt Phản Hồi:** Người dùng có quyền bác bỏ ngay lập tức toàn bộ phân tích của AI.
2. **Kích Hoạt Chế Độ Tự Phạt (Self-Correction Protocol):**
   - AI bắt buộc phải thừa nhận lỗi sai cụ thể đã vi phạm.
   - Tự động hạ điểm đánh giá độ sẵn sàng về mức thấp nhất.
   - Bắt buộc phải chuyển ngay lập tức sang vai trò **Independent QA Auditor** để viết lại kịch bản kiểm thử biên, tự chạy lại runtime và xuất file log lỗi chi tiết ra đĩa.
