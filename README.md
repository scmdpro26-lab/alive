# SCMD Auto Live (alive) — Autonomous AI Live Commerce & OBS Studio Engine

[![Python Version](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Tests](https://img.shields.io/badge/tests-399%20passed-brightgreen.svg)]()
[![Platform](https://img.shields.io/badge/platform-TikTok%20Live%20%7C%20OBS%209%3A16-black.svg)]()

Hệ thống Livestream Bán Hàng Tự Động Toàn Diện (Autonomous AI Live Commerce Engine) tích hợp Studio tương tác thời gian thực, Chatbot Mascot 3D bay lượn & nhào lộn 360°, giọng đọc Neural AI thế hệ mới, và điều phối OBS WebSocket thông minh tỷ lệ 9:16.

---

## 🌟 Tính Năng Nổi Bật (Key Highlights)

1. **🎬 4-Layer Video Architecture & WYSIWYG Studio:**
   - Điều phối 4 lớp hiển thị chuẩn TikTok 9:16: Lớp 1 (Video nền đa phân đoạn), Lớp 2 (Thẻ sản phẩm ghim 3 trạng thái), Lớp 3 (Mascot Chatbot AI), Lớp 4 (Âm thanh nền BGM & Sound FX).
   - Studio trực quan kéo-thả, chọn preset 1-chạm (`loadSamplePreset`), tự động khởi động OBS scenes không phá hủy (`Non-Destructive Scene Collection`).

2. **🤖 Super-Cute 3D Mascot AI Co-Host:**
   - Chế độ **Bay Lượn Tự Do (Dynamic Random Roam)** khắp vùng an toàn Safe-Zone với động lực học sóng hài đôi.
   - Kỹ xảo **Nhào Lộn 360° (3D Somersault Flip)** và **Bay Xoáy Ốc Vinh Danh (3D Spiral Lift-off)** khi chốt đơn thành công.
   - Đôi mắt LED OLED đổi biểu cảm (`★ ★` sao lấp lánh, cười vui `^_^`), bộ visualizer âm thanh 5 cột dancing theo giọng nói.

3. **🎙️ Resilient Neural Speech (VieNeu & Edge Cloud Fallback):**
   - Tích hợp giọng đọc AI thế hệ mới (Microsoft Edge Neural `Nam Minh`, `Hoài My`).
   - Bộ chuẩn hóa ngữ âm e-commerce tiếng Việt (`VNTextNormalizer` xử lý giá tiền, size áo, slang).
   - Tự động ngắt tiếng (Intelligent Ducking) nhạc nền và video khi AI phát biểu.

4. **⚡ Universal Commerce State Machine & SQLite WAL Persistence:**
   - Quản lý vòng đời sản phẩm (`UNPINNED` $\rightarrow$ `PIN_REQUESTED` $\rightarrow$ `PINNED` $\rightarrow$ `FLASH_SALE`).
   - Sổ cái đơn hàng bền vững SQLite WAL, tự động khấu trừ tồn kho an toàn.

---

## 🚀 Khởi Động Nhanh (Quick Start)

### 1. Cài đặt môi trường
```bash
# Clone repository
git clone https://github.com/scmdpro26-lab/alive.git
cd alive

# Tạo môi trường ảo và cài đặt dependencies
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Khởi chạy 1-Click
Chỉ cần nhấp đúp vào file **`KHOI_CHAY_LIVE.bat`** hoặc chạy lệnh:
```bash
.\.venv\Scripts\python.exe -m autolive.app.main
```
- **Studio Điều Khiển:** `http://localhost:8000/studio.html`
- **OBS Browser Source Overlay:** `http://localhost:8000/mc-overlay.html`
- **Dashboard Tổng Quan:** `http://localhost:8000/index.html`

---

## 🧪 Chạy Bộ Kiểm Thử (Run Tests)

Toàn bộ hệ thống được bảo đảm bằng 399 bài kiểm thử đơn vị, tích hợp và mô phỏng golden scenarios:
```bash
pytest -v
```

---

## 📜 Giấy Phép (License)
Bản quyền thuộc về **SCMD Tech** © 2026. Mọi quyền được bảo lưu.
