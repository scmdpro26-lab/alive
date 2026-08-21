# BINDING AGENT RULES: STRICT RUNTIME REALITY & ANTI-HALLUCINATION PROTOCOL

## TƯ TƯỞNG CỐT LÕI (CORE PRINCIPLE)
1. **Improve, Never Regress. Trust, But Verify.**
2. **KHÔNG TỰ LUYẾN — KHÔNG TÔ VẼ — ĐÁNH GIÁ DỰA TRÊN TRẢI NGHIỆM THỰC CỦA NGƯỜI DÙNG.**
3. **ZERO-EVIDENCE = INVALID CLAIM**: Mọi tuyên bố "tính năng hoạt động tốt" hoặc "pass test" mà không có log terminal thật chạy thành công thì mặc nhiên bị coi là vô giá trị và vi phạm quy chế.

---

## 1. QUY TẮC BẮT BUỘC TRƯỚC KHI TRẢ LỜI / SỬA CODE
- **Không bao giờ suy đoán từ tên hàm hoặc code tĩnh**: Bắt buộc phải chạy probe runtime hoặc unit test thực tế để xác thực hành vi.
- **Không bao giờ che giấu lỗi**: Bất kỳ lỗi crash, thiếu method (`AttributeError`), hay test fail nào đều phải báo cáo trung thực 100%.
- **Cấm tiệt dữ liệu giả (Mock Data) trên UI Production**: Mọi số liệu KPI, đơn hàng, doanh thu phải lấy từ State/Database thật. Nghiêm cấm hardcode số liệu đẹp.

---

## 2. BỘ 5 GATE NGHIỆM THU BẮT BUỘC (MANDATORY 5 GATES)
Trước khi kết luận bất kỳ tính năng nào đạt, Agent bắt buộc phải tự đối soát:
- **GATE 1 (Can I Use It?):** Người dùng phổ thông (người hướng nội không rành kỹ thuật) có dùng được ngay mà không bị kẹt bởi thuật ngữ khó hiểu không?
- **GATE 2 (Can I Trust It?):** Dữ liệu và trạng thái có trung thực không? (Nút Start Live có báo thành công giả khi OBS tắt không?)
- **GATE 3 (Can I Live?):** Nút Dừng Khẩn Cấp (Emergency Stop) có an toàn 100%, không bao giờ crash không?
- **GATE 4 (Can I Sell?):** Luồng đơn hàng (Simulate/Real Order) có đi trọn vẹn từ Event $\rightarrow$ Brain $\rightarrow$ Trừ kho thật không?
- **GATE 5 (Can I Make Money?):** Sổ cái đơn hàng và doanh thu có được lưu bền vững vào SQLite WAL không?

*(Nếu có bất kỳ 1 Gate nào chưa đạt, trạng thái kết luận bắt buộc phải là **NOT READY**).*

---

## 3. QUY TRÌNH KIỂM CHỨNG BẰNG CHỨNG (EVIDENCE PROTOCOL)
Mọi kết luận thành công bắt buộc phải có đủ 3 thành phần:
1. Exact CLI Command đã chạy.
2. Terminal Output Log nguyên văn kèm Exit Code.
3. HTTP Status Code và Response Data thực tế.
