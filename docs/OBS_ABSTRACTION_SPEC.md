# ĐẶC TẢ LỚP TRỪU TƯỢNG HÓA KẾT XUẤT OBS (OBS MEDIA ABSTRACTION SPEC)

> **Mục tiêu:** Định nghĩa cơ chế vận hành ngầm của OBS Studio như một **Universal Media Output Layer**, bảo đảm trải nghiệm người dùng đạt chuẩn **Zero-Friction** (người dùng cuối hoàn toàn không cần học hay tương tác với giao diện OBS).

---

## 1. NGUYÊN LÝ ZERO-FRICTION UX

Người dùng livestream thông thường không phải là chuyên gia kỹ thuật OBS. Vì vậy:

```text
                  GIAO DIỆN NGƯỜI DÙNG A-LIVE
             ┌────────────────────────────────────┐
             │  [1. Chọn Sản Phẩm]                │
             │  [2. Kết Nối Kênh: TikTok Shop ✓]  │
             │  [3. BẮT ĐẦU PHIÊN LIVE]           │
             └─────────────────┬──────────────────┘
                               │ 1-Click Launch
                               ▼
                A-LIVE AUTOMATION ORCHESTRATOR
 ┌─────────────────────────────────────────────────────────────┐
 │ 1. Khởi động A-Live Python Async Core Server               │
 │ 2. Khởi động OBS Studio ở chế độ tối giản / ngầm           │
 │ 3. Kết nối WebSocket v5 (localhost:4455)                    │
 │ 4. Thiết lập Scene Collection: 'A-LIVE-PRODUCTION'          │
 │ 5. Kích hoạt OBS Virtual Camera (--startvirtualcam)         │
 │ 6. Mở Web Dashboard trên trình duyệt mặc định               │
 └─────────────────────────────────────────────────────────────┘
```

---

## 2. KIẾN TRÚC SCENE & PHÂN LỚP ĐỒ HỌA TRONG OBS

A-Live điều khiển OBS thông qua 4 tầng layer phân định rành mạch:

```text
┌────────────────────────────────────────────────────────────────┐
│  LAYER 4: OVERLAY CANVAS                                       │
│  • Khung Chat thời gian thực (HTML/CSS Browser Source)         │
│  • Hiệu ứng Gift Animation / Pop-up mua hàng thành công        │
├────────────────────────────────────────────────────────────────┤
│  LAYER 3: LED BANNER & FLASH SALE BAR                          │
│  • Tên sản phẩm, Giá gốc, Giá Flash Sale, Tồn kho (Text GDI+)  │
│  • Đồng hồ đếm ngược Flash Sale (Countdown Dynamic Source)     │
├────────────────────────────────────────────────────────────────┤
│  LAYER 2: MC VIDEO / 3D AVATAR                                 │
│  • Video MC Loop / Video người mẫu thử đồ                      │
│  • Spout / NDI / Direct Capture từ VNyan 3D Avatar             │
├────────────────────────────────────────────────────────────────┤
│  LAYER 1: BACKGROUND & PRODUCT B-ROLL                          │
│  • Video B-Roll cận cảnh chất vải, góc quay 360 độ             │
│  • Phông nền livestream thương hiệu sang trọng                 │
└────────────────────────────────────────────────────────────────┘
```

---

## 3. TỰ ĐỘNG HÓA QUA OBS WEBSOCKET v5 RPC

Mọi biến đổi sân khấu đều được thực thi tự động qua `OBSWebSocketAdapter`:

| Thao tác nghiệp vụ | Lệnh WebSocket v5 tương ứng | Tham số tự động |
| :--- | :--- | :--- |
| Đổi phân đoạn kịch bản | `SetCurrentProgramScene` | `sceneName: "LIVE_MAIN"` / `"FLASH_SALE"` |
| Cập nhật tên sản phẩm | `SetInputSettings` | `inputName: "LED_PRODUCT_NAME"`, `settings: {"text": name}` |
| Cập nhật giá & giảm giá | `SetInputSettings` | `inputName: "LED_PRICE"`, `settings: {"text": price_str}` |
| Đổi video B-Roll | `SetInputSettings` | `inputName: "PRODUCT_VIDEO"`, `settings: {"local_file": path}` |
| Bật/tắt huy hiệu Hot Deal| `SetSourceVisibility` | `sceneName: "LIVE_MAIN"`, `source: "BADGE_DEAL"`, `visible: True` |
| Bật/tắt phát luồng | `StartStream` / `StopStream` | Tự động khi bấm Start/Stop Live trên Web UI |
| Bật Virtual Camera | `StartVirtualCam` | Tự động kích hoạt khi khởi chạy hệ thống |

---

## 4. CƠ CHẾ TỰ PHỤC HỒI & HEALTHCHECK (AUTO-RECOVERY)

1. **Heartbeat Polling:** A-Live gửi lệnh `GetVersion` tới OBS mỗi 5 giây. Nếu mất kết nối, tự động kích hoạt `reconnect_loop` với exponential backoff.
2. **Degraded Mode:** Nếu OBS bị tắt đột ngột, hệ thống vẫn duy trì logic kịch bản, âm thanh TTS và ghi nhận đơn hàng bình thường, đồng thời phát cảnh báo lên Web Dashboard để tự động bật lại OBS.
3. **Closed-Loop Visual Telemetry:** Dashboard định kỳ gửi frame ACK (`handle_telemetry_frame_ack`) để xác nhận OBS Browser Source đang hiển thị chính xác dữ liệu kịch bản.
