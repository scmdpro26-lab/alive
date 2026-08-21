# KIẾN TRÚC TỔNG THỂ A-LIVE v4.0 (UNIVERSAL LIVE COMMERCE OS)

> **Nguyên lý Thiết kế Số 1:** *"Platform-independent at the core, platform-specific at the edge."*

---

## I. TỔNG QUAN CHIẾN LƯỢC

Hệ thống **A-Live** được thiết kế để giải quyết bài toán thương mại phát trực tiếp (Live Commerce) dựa trên trí tuệ nhân tạo. Thay vì là một công cụ phụ thuộc cục bộ vào một nền tảng đơn lẻ, A-Live được định hình là **Hạ tầng Thương Mại Phát Trực Tiếp Đa Nền Tảng (AI Live Commerce Infrastructure)**.

### 1. Phân định Vai trò OBS
- **OBS không phải là đích đến.** OBS đóng vai trò là **Lớp Trừu Tượng Hóa Kết Xuất Phương Tiện (Universal Media Output Abstraction Layer)**.
- OBS chịu trách nhiệm: Chuẩn hóa đồ họa sân khấu (Scenes/Layers), hòa trộn âm thanh đa luồng (Multi-track Audio), quản lý nguồn video (Video Windows/AVW-VC) và phát sóng qua Virtual Camera / RTMP.
- **Trải nghiệm người dùng (UX):** Toàn bộ tương tác với OBS được đóng gói và ẩn hoàn toàn dưới nền (Zero-Friction Headless UX). Người dùng cuối chỉ thao tác với 2 bước: `[KẾT NỐI KÊNH]` $\rightarrow$ `[BẮT ĐẦU LIVE]`.

### 2. Phân định Vai trò Platform Adapters
- OBS giải quyết **MEDIA TRANSPORT** (Hình ảnh, âm thanh, luồng phát).
- Platform Adapters giải quyết **COMMERCE & EVENT SEMANTICS** (Giỏ hàng, ghim sản phẩm, bình luận, quà tặng, đơn hàng, chính sách sàn).

---

## II. KIẾN TRÚC 3 TẦNG ĐỘC LẬP (THE 3-LAYER ARCHITECTURE)

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                        LAYER 1 — COMMERCE BRAIN                         │
│  (Tài sản cốt lõi - Hoàn toàn không biết OBS hay giao thức phát sóng)    │
│                                                                         │
│  • Product Catalog & Live Queue Engine                                  │
│  • Campaign & Dynamic Script Generator (Veo3 / Gemini)                  │
│  • Dynamic Pricing & Flash Sale State Machines (FSM)                    │
│  • AI Sales Director & Buyer Intent Engine                              │
│  • PolicyEngineGuard (Chống bán phá giá, chống vi phạm chính sách)      │
│  • Orders Ledger & ACID Inventory Management (SQLite WAL)               │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ Intent / Script / Commercial Directives
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         LAYER 2 — LIVE ENGINE                           │
│     (Bộ điều phối phiên Live tự động - Độc lập với từng nền tảng)       │
│                                                                         │
│  • LiveDirector & Actuator Arbitrator (Trọng tài điều phối duy nhất)   │
│  • Priority Resume Queue & Lifecycle State Machine                      │
│  • TimelineEngine & Script Sequencer                                    │
│  • AudioDirector (Ưu tiên âm thanh, Ducking, Emergency Mute)            │
│  • AudioMixer (Quản lý 6 Audio Bus: Master, MC, Video, Music, SFX, Amb) │
│  • MusicEngine (Thư viện nhạc bản quyền & tự động chuyển cảnh)          │
│  • VideoManager (Quản lý Video Clips & Cửa sổ thời gian AVW-VC)         │
│  • MC / Avatar Gesture & Motion Controller (VNyan / 3D / Video)         │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ Standardized Media Pipeline
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│               UNIVERSAL MEDIA ABSTRACTION LAYER (OBS STUDIO)            │
│  • Quản lý ngầm qua WebSocket v5 RPC                                    │
│  • Chuẩn hóa Scene, Video Source, Overlay Canvas, Multi-channel Audio   │
│  • Cung cấp Virtual Camera & RTMP Stream đến các nền tảng               │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │ Standardized Video/Audio Stream
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      LAYER 3 — PLATFORM ADAPTERS                        │
│      (Đầu mối tích hợp biên - Chuẩn hóa Sự kiện & Thao tác sàn)         │
│                                                                         │
│  ┌───────────────────────┐ ┌──────────────────────┐ ┌─────────────────┐ │
│  │   TIKTOK LIVE ADAPTER │ │ ZALO COMMERCE ADAPTER│ │ FACEBOOK ADAPTER│ │
│  │(Reference Implement.) │ │     (Phase 3)        │ │    (Phase 4)    │ │
│  │ • Showcase Web Scraper│ │ • MiniApp Catalog    │ │ • Post/Live Chat│ │
│  │ • Pin/Unpin Webhook   │ │ • ZaloPay Order Sync │ │ • Keyword Order │ │
│  │ • LIVE Studio Stream  │ │ • Zalo Live Stream   │ │ • FB Live RTMP  │ │
│  └───────────────────────┘ └──────────────────────┘ └─────────────────┘ │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## III. VÒNG LẶP THƯƠNG MẠI HOÀN CHỈNH (THE MONEY LOOP)

Hệ thống vận hành theo chu trình khép kín, biến dữ liệu sản phẩm thành doanh thu thực tế:

```text
1. SẢN PHẨM (Product Vault / TikTok Showcase)
   │
   ▼
2. COMMERCE BRAIN (Phân tích giá sàn, tạo kịch bản, lập lịch xoay vòng)
   │
   ▼
3. LIVE ENGINE (Sinh giọng đọc TTS, điều phối nhạc nền, canh thời gian video)
   │
   ▼
4. OBS (Kết xuất sân khấu, trộn âm, xuất Virtual Camera & Audio Cable)
   │
   ▼
5. NỀN TẢNG (TikTok LIVE Studio / RTMP)
   │
   ▼
6. NGƯỜI XEM (Xem stream, đặt câu hỏi, bấm vào giỏ hàng)
   │
   ▼
7. SỰ KIỆN TƯƠNG TÁC (Comment / Tim / Giỏ hàng / Đơn hàng mới)
   │
   ▼
8. PLATFORM ADAPTER (Chuẩn hóa thành NormalizedEvent)
   │
   ▼
9. COMMERCE BRAIN (Tự động trả lời thắc mắc, kích hoạt giảm giá chốt đơn)
   │
   ▼
10. DOANH THU & HỌC HỎI (Cập nhật Sổ cái đơn hàng, tối ưu kịch bản phiên tiếp)
```

---

## IV. ĐẶC TẢ CHI TIẾT TỪNG TẦNG

### 1. LAYER 1: COMMERCE BRAIN
- **ProductQueueEngine:** Quản lý hàng đợi sản phẩm phát trực tiếp, trạng thái ghim (`PINNED`/`UNPINNED`), trạng thái tâm điểm kịch bản (`ACTIVE`), và các mức giá khuyến mãi.
- **CampaignGenerator:** Tự động tạo kịch bản bán hàng phân tầng 4 giai đoạn (`HOOK`, `BODY_BROLL`, `MODEL_TRYON`, `FOMO_CTA`) với 3 biến thể lời thoại chống spam, sinh prompt Veo3 sinh động theo từng ngành hàng (Thời trang, Công nghệ, Mỹ phẩm, Đồ gia dụng, Giày dép).
- **PolicyEngineGuard:** Người bảo vệ an toàn thương mại (Governance Barrier). Tự động từ chối các đề xuất giảm giá vượt quá biên lợi nhuận (`min_margin_percent`), chặn xoay vòng khi hết hàng (`SOLD_OUT`), ép buộc xác nhận thủ công khi ở chế độ `ASSISTED`.
- **SqliteDatabaseManager & Repositories:** Đảm bảo tính toàn vẹn ACID của Sổ cái đơn hàng (`orders_ledger`), tồn kho SKU, và thông tin phiên live theo cơ chế WAL mode.

### 2. LAYER 2: LIVE ENGINE
- **LiveDirector (Single Gatekeeper):** Trọng tài tối cao điều phối tài nguyên. Tuân thủ nguyên tắc:
  - `Event ≠ Intent ≠ Action`
  - `One actuator → One active owner`
  - Đánh giá quyền ưu tiên âm thanh (`AudioPriority`) từ khẩn cấp (`EMERGENCY = 0`) đến nhạc nền (`BGM = 10`).
  - Hỗ trợ cơ chế ngắt và khôi phục thông minh (`INTERRUPT_AND_EXECUTE` $\rightarrow$ `RESUMED`).
- **TimelineEngine:** Vận hành kịch bản phiên live theo thời gian thực, đồng bộ cửa sổ video ảo (`AVW-VC`), kích hoạt MC ảo thuyết minh khi video không có tiếng (`Single-Narration Mechanism`), duy trì nhịp thở tự nhiên giữa các phân đoạn.
- **AudioDirector & AudioMixer:** Quản lý 6 bus âm thanh độc lập với bộ làm mượt âm lượng (`Attack Envelope = 200ms`), tự động né tiếng (`Ducking`) khi MC hoặc Video phát biểu, hỗ trợ ngắt âm thanh khẩn cấp toàn hệ thống (`emergency_mute_all`).

### 3. UNIVERSAL MEDIA LAYER (OBS STUDIO)
- **Tự động hóa hoàn toàn:** Khởi động tự động cùng A-Live, bật sẵn Virtual Camera (`--startvirtualcam`).
- **Dynamic Media Updates:** Cập nhật video sản phẩm, LED wall, banner giảm giá thời gian thực thông qua OBS WebSocket v5 RPC mà không cần người dùng can thiệp thủ công.

### 4. LAYER 3: PLATFORM ADAPTERS
- **TikTok Adapter (Reference Implementation):**
  - Đồng bộ Showcase sản phẩm (`TikTokShowcaseSyncService`).
  - Đồng bộ ghim/bỏ ghim sản phẩm thời gian thực (`PRODUCT_PIN_SYNC`).
  - Tiếp nhận sự kiện tương tác từ phòng live (Comment, Order, Gift, Like, Follow).
- **Contract Mở Rộng:** Các adapter trong tương lai (Zalo, Facebook, YouTube) chỉ cần cài đặt giao diện `PlatformAdapterInterface`, chuyển đổi sự kiện sàn về `NormalizedEvent` để Commerce Brain tiếp nhận.

---

## V. LỘ TRÌNH TRIỂN KHAI THEO GIAI ĐOẠN

```text
PHASE 1: HOÀN THIỆN REFERENCE IMPLEMENTATION (TikTok + OBS)
└── Đạt mục tiêu: Live Thật → Tương Tác Thật → Giỏ Hàng Thật → Đơn Hàng Thật → Doanh Thu Thật.

PHASE 2: CHUẨN HÓA CONTRACT & SDK
└── Tách bạch hoàn toàn PlatformAdapter Interface, đóng gói tài liệu SDK mở rộng.

PHASE 3: ZALO LIVE COMMERCE ADAPTER
└── Tích hợp Zalo MiniApp Catalog & ZaloPay Order Webhook.

PHASE 4: FACEBOOK LIVE SHOPPING ADAPTER
└── Tích hợp Fanpage Comment-to-Order Automation & Messenger Notification.

PHASE 5: YOUTUBE LIVE SHOPPING ADAPTER
└── Tích hợp YouTube Live Chat, SuperChat Alerts & Shopping Tab.
```
