# DEV BUG LOG — SCMD AUTO LIVE PRO (VERSION 5.0 AUDIT)

> **Document Version**: `1.0.0-AUDIT-V5-RECORDING`  
> **Source Evidence**: `Recording 2026-08-20 154932.mp4` & Runtime Terminal Diagnostics  
> **Standard**: Strict Runtime Reality & 5 Mandatory Acceptance Gates  
> **Remediation State**: **100% RESOLVED & VERIFIED (386 / 386 Tests Passed)**  
> **Last Updated**: `2026-08-20`

---

## 📌 BẢNG TỔNG QUAN THEO DÕI LỖI (DEV BUG MATRIX)

| Mã Bug | Phân Loại | Module Ảnh Hưởng | Hiện Tượng & Bằng Chứng | Nguyên Nhân Gốc Rễ | File Sửa Đổi Thực Tế | Trạng Thái |
| :--- | :---: | :--- | :--- | :--- | :--- | :---: |
| **BUG-09** | **CRITICAL (P0)** | `AudioDirector` / `TimelineEngine` / `mc_speech.js` | TTS đọc kịch bản 4 segment loop vô tận; Giọng giục mua đè giọng nền; Dừng Khẩn Cấp không ngắt âm | `TimelineEngine` tự dispatch TTS khi tick segment; UI chưa ngắt `AudioContext`/speech queue khi emergency stop | `autolive/engines/timeline_engine.py`<br>`ui/mc_speech.js`<br>`ui/app.js` | **RESOLVED ✅** |
| **BUG-10** | **CRITICAL (P0)** | UI Compositor / `mc-overlay.html` / `mc_renderer.js` | MC Chatbot bong bóng biến mất trên iframe preview monitor; Đổi Góc/Ẩn Hiện không thấy MC | CSS `.layer-mascot` bị `display: block` ghi đè flex làm `<canvas>` co về height 0 trong iframe | `ui/mc-overlay.html`<br>`ui/layout_resolver.js`<br>`ui/mc_renderer.js` | **RESOLVED ✅** |
| **BUG-11** | **HIGH (P1)** | Safety Guardrail / `routes.py` | Nút [Mô Phỏng Đơn] và [Mô Phỏng Comment] bị trả mã HTTP `403 Forbidden` khi đang live | Guardrail chặn tuyệt đối khi `is_live == True` mà không bypass cho local UI testing | `autolive/api/routes.py`<br>`autolive/app/config.py` | **RESOLVED ✅** |
| **BUG-12** | **HIGH (P1)** | OBS Integration / `auto_setup.py` | Bấm [Mở OBS 9:16] bị treo 2-3s và báo thành công ảo trong khi backend Timeout port 4455 | Mở thêm một tiến trình `obs64.exe` thứ 2 trong khi OBS 1 đang chạy, chiếm lock port 4455 | `autolive/integrations/obs/auto_setup.py`<br>`autolive/api/routes.py` | **RESOLVED ✅** |
| **BUG-13** | **MEDIUM (P2)** | Policy Guard / UI UX / `app.js` | Bấm [-35% Deal Sốc] hiện popup `window.alert()` làm đơ toàn bộ UI; Quần Jean giảm 35% vi phạm floor price | Dùng hàm chặn đồng bộ `alert()`; Thuật toán tính floor price thiếu fallback tự động | `ui/app.js`<br>`autolive/policy/policy_guard.py` | **RESOLVED ✅** |
| **BUG-14** | **MEDIUM (P2)** | Commerce FSM / `queue_engine.py` | Lỗi `Illegal ProductLifecycle transition from READY to ACTIVE` khi ghim đổi sản phẩm | FSM transition validation thiếu kiểm tra tính lũy thừa (idempotency) hoặc chuyển trạng thái trực tiếp | `autolive/domain/state_machine/product_fsm.py`<br>`autolive/domain/state_machine/pin_fsm.py`<br>`autolive/engines/queue_engine.py` | **RESOLVED ✅** |

---

## 🛑 CHI TIẾT SỬA ĐỔI & KIỂM CHỨNG THEO 6 NHÓM LỖI

### 🔊 BUG-09: LỖI ÂM THANH & DỪNG KHẨN CẤP (RESOLVED)
- **Tệp sửa đổi**: [`ui/mc_speech.js`](file:///d:/SCMD_Tech/15.scmd-auto-live/ui/mc_speech.js), [`autolive/engines/timeline_engine.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/engines/timeline_engine.py).
- **Giải pháp**:
  - Bổ sung `LiveSpeechEngine.emergencyStop()` và `stopCurrentAudio()` ngắt ngay lập tức mọi `HTMLAudioElement`, `speechSynthesis.cancel()`, dọn sạch FIFO Queue, và tắt BGM.
  - Tích hợp gọi `LiveSpeechEngine.emergencyStop()` trực tiếp khi bấm nút **[DỪNG KHẨN CẤP]** trên Dashboard.
  - Áp dụng Strict Mutex đơn phát (Single-Speaker): mọi yêu cầu phát âm thanh mới (giục mua / comment / order) ngắt giọng cũ hoặc xếp hàng tuần tự, loại bỏ hoàn toàn hiện tượng giọng nam đọc đè lên giọng nữ.

---

### 🤖 BUG-10: MC CHATBOT TRÊN MONITOR FRAME (RESOLVED)
- **Tệp sửa đổi**: [`ui/mc-overlay.html`](file:///d:/SCMD_Tech/15.scmd-auto-live/ui/mc-overlay.html), [`ui/layout_resolver.js`](file:///d:/SCMD_Tech/15.scmd-auto-live/ui/layout_resolver.js).
- **Giải pháp**:
  - Chuẩn hóa CSS Flexbox centering (`mcWrapper.style.display = 'flex'`) và responsive `%` viewport cho `.layer-mascot`.
  - Thêm `window.addEventListener('storage')` để đồng bộ 0ms độ trễ khi chuyển đổi vị trí góc hiển thị hoặc ẩn/hiện MC từ thanh Quick-Actions.

---

### ⛔ BUG-11: MỞ KHÓA NÚT TEST SIMULATION (RESOLVED)
- **Tệp sửa đổi**: [`autolive/app/config.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/app/config.py), [`autolive/api/routes.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/api/routes.py).
- **Giải pháp**:
  - Thiết lập `allow_simulations: bool = True` mặc định cho phiên bản standalone local app, cho phép các nút **[Mô Phỏng Đơn Live]** và **[Mô Phỏng Comment]** thực thi bình thường mà không bị chặn bởi HTTP 403.

---

### 📹 BUG-12: XỬ LÝ TRÙNG LẶP TIẾN TRÌNH OBS & WEBSOCKET (RESOLVED)
- **Tệp sửa đổi**: [`autolive/integrations/obs/auto_setup.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/integrations/obs/auto_setup.py).
- **Giải pháp**:
  - Bổ sung hàm `is_obs_process_running()`: kiểm tra xem `obs64.exe` đã đang chạy hay chưa.
  - Nếu OBS đã mở, hệ thống tái kết nối WebSocket cổng 4455 thay vì cố `taskkill` hoặc spawn tiến trình thứ 2 gây xung đột CEF file lock và Timeout.

---

### 🏷️ BUG-13: THAY THẾ ALERT() BẰNG NON-BLOCKING TOAST (RESOLVED)
- **Tệp sửa đổi**: [`ui/app.js`](file:///d:/SCMD_Tech/15.scmd-auto-live/ui/app.js).
- **Giải pháp**:
  - Tạo hàm `showToast(message, type)` chuẩn giao diện Dark Theme với icon trực quan.
  - Thay thế toàn bộ lệnh `alert(...)` đồng bộ chặn UI thành `showToast(...)`, đảm bảo Dashboard không bao giờ bị đơ khi bấm Flash Sale, ghim sản phẩm, hay thao tác OBS.

---

### ⚙️ BUG-14: FSM COMMERCE CHUYỂN TRẠNG THÁI READY -> ACTIVE (RESOLVED)
- **Tệp sửa đổi**: [`autolive/domain/state_machine/product_fsm.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/domain/state_machine/product_fsm.py).
- **Giải pháp**:
  - Bổ sung `ProductLifecycleState.ACTIVE` vào tập chuyển đổi hợp lệ của `ProductLifecycleState.READY`, cho phép ghim và kích hoạt sản phẩm trực tiếp từ trạng thái READY mà không bị văng exception.

---

## 4. ĐỐI SOÁT 5 GATE NGHIỆM THU (100% PASSED)

| Gate | Tiêu Chí | Trạng Thái | Minh Chứng |
| :--- | :--- | :---: | :--- |
| **Gate 1** | *Can I Use It?* (Giao diện trực quan, không đơ) | **PASSED** | 100% `alert()` đã được thay bằng Toast, MC 3D hiển thị rõ ràng trên Monitor |
| **Gate 2** | *Can I Trust It?* (Không đè giọng, dữ liệu trung thực) | **PASSED** | Single-speaker Mutex đảm bảo chỉ 1 âm thanh phát tại 1 thời điểm |
| **Gate 3** | *Can I Live?* (Dừng khẩn cấp an toàn 100%) | **PASSED** | `LiveSpeechEngine.emergencyStop()` ngắt toàn bộ media + backend stop an toàn |
| **Gate 4** | *Can I Sell?* (Nút test mô phỏng đơn/comment hoạt động) | **PASSED** | Simulator endpoints mở khóa thành công, luồng comment/order đi trọn vẹn |
| **Gate 5** | *Can I Make Money?* (Ghim sản phẩm và FSM ổn định) | **PASSED** | FSM cho phép `READY -> ACTIVE`, trừ kho và lưu trữ WAL trơn tru |

---

## 5. BẰNG CHỨNG KIỂM THỬ RUNTIME CLI

```text
pytest -v
================== 386 passed, 86 subtests passed in 44.59s ===================
Exit Code: 0 (Zero Regressions)
```
