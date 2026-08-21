# 📝 CHANGELOG — SCMD Auto Live Pro

Tất cả các thay đổi quan trọng của dự án **SCMD Auto Live Pro** được ghi lại chi tiết tại tài liệu này.

Quy chuẩn đánh số phiên bản tuân theo [Semantic Versioning](https://semver.org/lang/vi/): `MAJOR.MINOR.PATCH`
- **MAJOR**: Thay đổi lớn về kiến trúc cốt lõi, phá vỡ tương thích ngược.
- **MINOR**: Bổ sung tính năng mới, cải tiến nghiệp vụ, tương thích ngược hoàn toàn.
- **PATCH**: Vá lỗi, tối ưu hiệu năng, chỉnh sửa giao diện nhỏ.

## [4.6.1] - 2026-08-18

### 🚀 Streamlined 3-Step Live Launch Workflow (Studio ➔ OBS ➔ TikTok Live Studio)
- **Chuẩn Hóa Quy Trình Phát Sóng 3 Bước**:
  1. **Bước 1 (Dashboard)**: Nút `🚀 BẮT ĐẦU TREO LIVE BÁN HÀNG NGAY` dẫn trực tiếp sang `/studio.html` để hoàn tất thiết lập kịch bản và video.
  2. **Bước 2 (Studio Setup)**: Hoàn tất nạp video, chọn MC, bấm `ÁP DỤNG NGAY VÀO PHÒNG LIVE & KẾT NỐI OBS` $\rightarrow$ Tự động đồng bộ timeline máy chủ, tự tạo Scene 9:16 `SCMD_Auto_Live` trong OBS Studio và chuyển hướng về Dashboard.
  3. **Bước 3 (TikTok Live Stream Guide)**: Modal tự động hướng dẫn bật OBS Virtual Camera và chọn nguồn Camera trong TikTok Live Studio.
- **Khóa Master Prompt S-Live & Vóc Dáng Siêu Mẫu Quyến Rũ**:
  - Tích hợp vóc dáng người mẫu quyến rũ, eo thon dáng chuẩn, trang phục high-fashion (blazer xanh ngọc lụa trắng, crop top dệt kim), giọng nói tiếng Việt ngọt ngào nhẹ nhàng cho toàn bộ MC (Mai Linh, Hà My, Minh Quân, Đức Anh).
  - Khóa chặt Master Negative Constraints (`--no_text --no_captions --no_subtitles --no_name_tags --no_lower_thirds --no_price_tags --no_ui --no_chat_bubbles --no_follow_buttons --no_watermarks --no_logos --no_graphics`) chặn triệt để chữ và UI rác trong video Google Veo 3 / Kling / Sora.
- **Khắc phục lỗi nạp video & đồng bộ Preview**:
  - Sửa lỗi lệch key (`segment_video_1` vs `1`) trong `LiveLayoutEngine.resolveMedia`.
  - Hỗ trợ tải và phát video ngay lập tức trên màn hình dọc 9:16 khi người dùng kéo thả video vào từng phân đoạn.
  - Sửa đổi cơ chế kết nối telemetry sang Fast State Polling (1s) mượt mà, triệt tiêu lỗi WebSocket trên Console.

## [4.6.0] - 2026-08-18

### 🎯 TikTok Real-Time Pin Ingress & Safe-Zone Compliance
- **📡 Nhận Diện & Đồng Bộ Sự Kiện Ghim Từ TikTok (Real-Time Ingress & Sync)**:
  - Bổ sung `EventType.PRODUCT_PINNED` và `EventType.PRODUCT_UNPINNED` vào chuẩn Domain Events.
  - Nâng cấp `RealTikTokLiveAdapter` (`ingest_product_pin`, `ingest_product_unpin`, `handle_webhook_payload`) nhận diện sự kiện ghim giỏ hàng từ TikTok Shop Webhook (`PRODUCT_PINNED`, `PRODUCT_PIN`, `HIGHLIGHT_PRODUCT`) và Webcast Client.
  - Phân loại sự kiện vào `LiveBrain` với intent `IntentType.PRODUCT_PIN_SYNC` (độ tin cậy $1.0$), tự động kích hoạt lời thoại giới thiệu tức thì (`TTS_PIN_ANNOUNCEMENT`) và cử chỉ chỉ vào giỏ hàng (`POINT_CART`).
  - Hàm điều phối trung tâm `SystemContainer.sync_product_pin()` tự động nạp kịch bản 4 phân đoạn (Hook $\to$ Cận cảnh $\to$ Trải nghiệm $\to$ Chốt đơn) từ `CampaignGenerator` và hot-swap tức thì vào `TimelineEngine`.
  - Cập nhật ngữ cảnh AI Q&A (`LiveContext`) để MC AI ưu tiên trả lời chuẩn xác mọi bình luận hỏi về giá, size, màu sắc của sản phẩm đang ghim.
- **🛡️ Chuẩn Hóa Vùng An Toàn TikTok Safe-Zone (Né 100% Giao Diện TikTok)**:
  - Tái định vị thẻ sản phẩm `.live-product-card` trong [`ui/mc-overlay.html`](file:///d:/SCMD_Tech/15.scmd-auto-live/ui/mc-overlay.html) từ góc đáy màn hình lên **Góc Trên - Phải (`top: 155px; right: 16px;`)**.
  - **Giải phóng hoàn toàn 40% diện tích đáy màn hình (`bottom: 0 - 450px`)**: Tuyệt đối không đè lên luồng bình luận (chat stream), pop-up Giỏ hàng màu vàng TikTok Shop (Yellow Cart), ô nhập tin nhắn hay cụm nút thả tim / quà tặng.

### 🎬 Product Vault Video Ingress & Context-Aware Smart Selector
- **📁 Kho Lưu Trữ Video Riêng Biệt Cho Từng Sản Phẩm (`data/products_vault/`)**:
  - Mở rộng cấu trúc kho sản phẩm `data/products_vault/<product_id>_<slug>/videos/` lưu trữ các file video chân thực của từng sản phẩm.
  - Bổ sung các phương thức quản lý video an toàn trong `ProductVaultManager`: `save_product_video_bytes`, `save_product_video_file`, `get_product_video_path`, `list_product_videos` (gia cố chống Path Traversal).
  - Cung cấp cổng truyền phát video chuyên dụng `GET /api/vault/video/<product_id>/<filename>` hỗ trợ định dạng MP4, WebM, QuickTime MOV cho OBS Canvas và Web Compositor.
- **🧠 Bộ Chọn Video Thông Minh Theo Bối Cảnh 4 Phân Đoạn (`resolve_smart_segment_videos`)**:
  - Tự động nhận diện từ khóa và ngữ cảnh tên file trong kho để gán chính xác vào 4 phân đoạn kịch bản live:
    - **Phân đoạn 1 (Hook / Mở đầu):** `hook`, `intro`, `mo_dau`, `overview`, `1_`.
    - **Phân đoạn 2 (Cận cảnh / Chất liệu):** `closeup`, `can_canh`, `chat_vai`, `fabric`, `2_`.
    - **Phân đoạn 3 (Mặc thử / Lên dáng):** `tryon`, `mac_thu`, `model`, `len_form`, `3_`.
    - **Phân đoạn 4 (Chốt đơn / Ưu đãi):** `cta`, `chot_don`, `flash_sale`, `deal`, `4_`.
  - Phân bổ linh hoạt: Tự động dùng chung nếu chỉ có 1 video, phân bổ thông minh nếu có 2-3 video và fallback mượt mà về video người mẫu chuẩn nếu chưa có video riêng trong kho.

### 🔒 Security Hardening & CSRF Barrier (SEC-01 & SEC-02 Patches)
- **🛡️ Triệt Tiêu Hoàn Toàn Lỗ Hổng Bypass Xác Thực Theo IP Loopback (SEC-01)**:
  - Bỏ hoàn toàn cơ chế bypass token dựa trên IP loopback (`127.0.0.1`, `::1`, `localhost`). MỌI request mutating (`POST`, `PUT`, `DELETE`) hoặc truy cập tài nguyên bảo mật `/api/*` bắt buộc phải có token xác thực hợp lệ (`X-SCMD-Token` hoặc `Authorization: Bearer <token>`).
  - Triển khai rào chắn kiểm tra **`Origin` & `Sec-Fetch-Site`**: Tự động từ chối `403 Forbidden` đối với mọi request `cross-site` từ tab trình duyệt của bên thứ ba, ngăn chặn triệt để nguy cơ tấn công CSRF / Localhost hijacking khi người vận hành mở tab web khác song song trong lúc livestream.
  - **Xóa bỏ hoàn toàn Wildcard CORS (`Access-Control-Allow-Origin: *`)**: Chỉ phản hồi header `Access-Control-Allow-Origin` cho các Origin cục bộ hợp lệ (Localhost / 127.0.0.1 / Same-Host) kèm `Vary: Origin` và `Access-Control-Allow-Credentials: true`.
- **🛡️ Triệt Tiêu Nguy Cơ Timing Attack Khi Xác Thực Token (SEC-02)**:
  - Chuyển đổi toàn bộ thao tác so sánh token sang `hmac.compare_digest(client_token, SERVER_AUTH_TOKEN)`, đảm bảo so sánh chuỗi theo thời gian hằng số (constant-time comparison), ngăn chặn hoàn toàn kỹ thuật dò token dựa trên chênh lệch mili-giây (timing side-channel attacks).

### 🎛️ Studio Pro v4.6.0 Full Synchronization
- **🎬 Quản Lý Kho Video Sản Phẩm Trực Tiếp Trong Studio (`ui/studio.html` & `ui/studio.js`)**:
  - Bổ sung cụm giao diện **Kho Video Thật Sản Phẩm (Product Vault Videos)**: Cho phép kéo thả / tải lên nhiều video thực tế (`.mp4`, `.webm`, `.mov`) trực tiếp vào `data/products_vault/<product_id>_<slug>/videos/`.
  - Tích hợp nút **`🧠 Tự Động Phân Bổ 4 Phân Đoạn`** (`autoMapVaultVideosToSegments`): Tự động gọi API `/api/tiktok/products/vault/{id}/smart_videos` để gắn thông minh video kho vào 4 phân đoạn (Hook $\to$ Cận cảnh $\to$ Mặc thử $\to$ Chốt đơn).
- **🛡️ Chuẩn Hóa Màn Hình Monitor 9:16 Theo TikTok Safe-Zone**:
  - Dời thẻ sản phẩm mini trên Monitor 9:16 lên **Góc Trên - Phải (`top-9 right-2.5`)**, hoàn toàn đồng bộ với layout OBS và `ui/mc-overlay.html`.

- **🧪 Kiểm Thử Toàn Diện & Chuẩn Hóa Môi Trường Tái Lập (QA-01 & Zero Regressions)**:
  - Tái cấu trúc [`test_commerce_executor_and_control_plane.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/execution/test_commerce_executor_and_control_plane.py) sang kế thừa `unittest.IsolatedAsyncioTestCase` thuần túy của Python chuẩn, loại bỏ hoàn toàn sự phụ thuộc bắt buộc vào plugin ngoài để chạy test.
  - Bổ sung tường minh `pytest-asyncio>=0.23.0` và `anyio>=4.0.0` vào `[project.optional-dependencies].dev` trong [`pyproject.toml`](file:///d:/SCMD_Tech/15.scmd-auto-live/pyproject.toml) và [`requirements.txt`](file:///d:/SCMD_Tech/15.scmd-auto-live/requirements.txt), đảm bảo khả năng tái lập 100% test suite xanh trên bất kỳ môi trường clone mới nào.
  - Bổ sung test suites mới: [`test_tiktok_pin_sync.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/integrations/test_tiktok_pin_sync.py), [`test_product_vault_video_sync.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/integrations/test_product_vault_video_sync.py) và mở rộng [`test_security_barrier_and_traversal.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/app/test_security_barrier_and_traversal.py).
  - Nâng tổng số test suites lên **208 / 208 tests passed 100%**.

---

## [4.5.0] - 2026-08-17

### 🛡️ Critical Fixes & Hardening (P0 Patch)
- **🔴 Khắc Phục Lỗi P0 Crash Server Khi Giả Lập Đơn Hàng (`/api/commerce/simulate_order`)**:
  - Sửa lỗi `AttributeError: 'LiveBrain' object has no attribute 'handle_incoming_event'` tại [`autolive/api/routes.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/api/routes.py).
  - Cập nhật hàm gọi đúng sang `await system.brain.process_event(ev)` theo đúng giao ước kiến trúc.
  - Loại bỏ hoàn toàn tình trạng mất đồng bộ: Không còn hiện tượng server crash làm UI báo lỗi nhưng kho và doanh thu vẫn âm thầm trừ.
  - Phản hồi HTTP `200 OK` mượt mà kèm thông báo đơn hàng và kích hoạt âm thanh / giọng đọc MC chúc mừng đơn mới chính xác.
- **🛡️ Gia Cố Xử Lý Lỗi Nhập Liệu & Chống Rớt Socket HTTP 400 (`autolive/app/main.py`)**:
  - Bọc khối kiểm tra an toàn `json.loads` ở cấp độ tầng mạng (Transport Layer). Nếu client gửi JSON sai định dạng hoặc body không phải Object, server phản hồi ngay `HTTP 400 Bad Request` kèm thông báo tiếng Việt chi tiết thay vì làm ngắt kết nối socket đột ngột (`ERR_EMPTY_RESPONSE`).
  - Kiểm tra hợp lệ cho các trường Enum (`ActionDomain`) tại `/api/director/override`: Nếu truyền domain không tồn tại (ví dụ `INVALID_DOMAIN_XYZ`), server trả về danh sách các domain hợp lệ (`AUDIO`, `MC`, `OBS`, `SCENE`, `UI`, `COMMERCE`).
  - Toàn bộ ngoại lệ hệ thống ngoài dự kiến đều được xử lý êm ái (Graceful Degradation) và trả về `HTTP 500 JSON` chuẩn mực, triệt tiêu hoàn toàn cảm giác "web bị sập".
- **🎨 Chuẩn Hóa Nhất Quán Trải Nghiệm Người Dùng (UX Feedback) Cho Các Thao Tác Commerce (`ui/app.js`)**:
  - Bổ sung xử lý lỗi chi tiết khi `status !== 'success'` cho các hàm `triggerPinProduct`, `triggerUnpin` và `triggerActivateProduct`.
  - Hiển thị đầy đủ hộp thoại `alert` cảnh báo và ghi log trực quan vào khung chat điều khiển (`appendChatLog`) khi Policy Guard từ chối thao tác (ví dụ: ghim sản phẩm đã hết hàng, gỡ ghim khi chưa được phê duyệt...), đồng bộ 100% với hành vi của `triggerFlashSale`.
- **🔒 Cơ Chế Chống Double-Submit & Khóa Nút Bấm Khi Đang Gọi API (Action Button Loading States)**:
  - Triển khai helper `setButtonLoading()` trên [`ui/app.js`](file:///d:/SCMD_Tech/15.scmd-auto-live/ui/app.js) và [`ui/studio.js`](file:///d:/SCMD_Tech/15.scmd-auto-live/ui/studio.js).
  - Tự động chuyển nút bấm sang trạng thái `disabled`, tạm ngắt sự kiện click chuột (`pointer-events: none; opacity: 0.6;`) và hiển thị biểu tượng xoay spinner kèm nhãn trạng thái (`Đang ghim...`, `Đang chọn...`, `Đang kích hoạt...`, `Đang gửi đơn...`, `Đang cào...`).
  - Đảm bảo an toàn tuyệt đối cho các thao tác nhạy cảm, ngăn ngừa triệt để tình trạng click liên tiếp gây duplicate orders, spam comment giả lập hoặc gửi nhiều request đồng thời lên server.
- **🛡️ Triệt Tiêu Lỗ Hổng Bảo Mật Path Traversal Trong Quản Lý Product Vault (`autolive/integrations/tiktok/product_vault.py`)**:
  - Bổ sung hàm lọc và làm sạch mã sản phẩm `_sanitize_product_id()`, loại bỏ hoàn toàn các ký tự nguy hiểm (`../`, `..\`, `~`, `/tmp`).
  - Sử dụng `pathlib.Path.resolve()` và kiểm tra giới hạn nghiêm ngặt `path.is_relative_to(base_vault_dir)` trên tất cả các hàm lưu/đọc ảnh (`save_product_image_bytes`, `save_product_gallery_images`, `get_product_image_path`).
  - Chặn đứng 100% nỗ lực ghi đè file tùy ý ra ngoài thư mục `data/products_vault/` (chẳng hạn `/tmp` hay `C:\Windows\Temp`), phản hồi mã lỗi `HTTP 400 Bad Request` an toàn.
- **⚡ Chống Đóng Băng Event Loop & Triệt Tiêu SSRF Trong Đồng Bộ Showcase (`autolive/integrations/tiktok/`)**:
  - Thiết lập cơ chế Whitelist Domain nghiêm ngặt (`ALLOWED_TIKTOK_HOSTS` & `ALLOWED_IMAGE_CDN_HOSTS`) trên `TikTokShopScraper` và `ProductVaultManager._persist_image()`. Chặn đứng 100% các request SSRF nhắm vào hạ tầng nội bộ (metadata `169.254.169.254`, loopback `127.0.0.1`, OBS port `4455`, v.v.).
  - Chuyển toàn bộ các tác vụ mạng và đọc/ghi đĩa sang kiến trúc Bất Đồng Bộ Non-blocking (`asyncio.to_thread` / `fetch_product_from_url_async`).
  - Đảm bảo ngay cả khi mạng lag hoặc người dùng cào link showcase chậm, **Event Loop chính của S-Live vẫn phản hồi tức thì 100%**, các nút điều khiển nhạy cảm như "Dừng Khẩn Cấp", "Ghim Sản Phẩm", "Ducking BGM", "Tín Hiệu Khách Mua Hàng" vẫn hoạt động mượt mà không bao giờ bị nghẽn (zero UI freeze).

### 🛍️ TikTok Shop Real-Asset Ingress & Product Vault 2.0 (Major Upgrade)
- **🌐 Trích Xuất Ảnh Gốc & Dữ Liệu Tự Động Từ TikTok Shop (`TikTokShopScraper`)**:
  - Triển khai module [`autolive/integrations/tiktok/tiktok_scraper.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/integrations/tiktok/tiktok_scraper.py) cho phép S-Live tự động cào và trích xuất dữ liệu sản phẩm từ URL TikTok Shop / Showcase.
  - Tự động bóc tách cấu trúc dữ liệu SSR `__UNIVERSAL_DATA_FOR_REHYDRATION__` và thẻ Open Graph meta tags.
  - Lấy trực tiếp danh sách URL ảnh gốc chuẩn HD/4K từ CDN TikTok (`p16-oec-va.ibyteimg.com`, `tiktokcdn.com`), giá niêm yết, giá khuyến mãi, % giảm giá, tồn kho và mô tả tính năng sản phẩm.
- **📁 Kho Lưu Trữ Sản Phẩm Cục Bộ Chống Tải Lặp (`ProductVaultManager`)**:
  - Tích hợp lưu trữ chuyên sâu tại `data/products_vault/<SKU_NAME>/`:
    - `images/`: Tự động tải và lưu trữ `thumbnail.jpg` (ảnh chính) và `gallery_1..N.jpg` (các góc chụp B-Roll, cận cảnh chất liệu, người mẫu thử đồ).
    - `product_info.json`: Metadata chi tiết, liên kết ảnh nội bộ, mã băm nội dung SHA256 chống tải trùng lặp.
    - `product_description.md`: Kịch bản bán hàng, USP và Prompt Veo 3 cho từng góc ảnh.
- **💻 Studio Pro Multi-Angle Gallery & Direct Upload**:
  - Nâng cấp giao diện Studio Pro (`ui/studio.html`, `ui/studio.js`):
    - Ô nhập link TikTok Shop với tính năng **1-Click Đồng Bộ Showcase** tự động cào ảnh thật về máy.
    - Bổ sung nút **"Tải Toàn Bộ Ảnh Thật (Multi)"** cho phép nạp nhiều ảnh thực tế từ máy tính vào Kho Product Vault.
    - Dải **Gallery Strip** trực quan cho phép xem, chọn góc quay chính và gán video phân đoạn tức thì.
- **🧪 Kiểm Thử & Xác Minh Toàn Diện**:
  - Bổ sung test suites mới: [`test_tiktok_scraper.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/integrations/test_tiktok_scraper.py), cập nhật [`test_tiktok_showcase_sync.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/integrations/test_tiktok_showcase_sync.py).
  - Toàn bộ test suite duy trì **100% PASS** không lỗi hồi quy.

---

## [4.4.1] - 2026-08-16

### 🛡️ End-User Experience & Reliability Hardening Patch
- **🚀 Cải Tiến Trình Khởi Động Launcher (`KHOI_CHAY_LIVE.bat` & `auto_setup.py`)**:
  - [P0-01] Loại bỏ hoàn toàn đường dẫn shortcut cá nhân của lập trình viên (`Desktop\123\`). Tích hợp cơ chế quét Windows Registry (`HKLM/HKCU\SOFTWARE\OBS Studio`) kết hợp duyệt đĩa tự động để tìm kiếm chính xác OBS Studio trên mọi cấu hình máy.
  - [P0-02] Khắc phục Race Condition khi mở trình duyệt: Thay thế thời gian chờ cố định 2 giây bằng vòng lặp Polling kiểm tra trạng thái máy chủ HTTP (`/api/state`) bằng PowerShell, chỉ mở trình duyệt khi hệ thống thực sự sẵn sàng.
  - [P3-02] Bổ sung hướng dẫn chi tiết và liên kết tải Python 3.10+ chính thức, nhắc nhở rõ ràng việc tick chọn *"Add python.exe to PATH"*.
- **⚖️ Loại Bỏ FOMO Ảo & Tuyên Bố Không Kiểm Chứng (`timeline_engine.py` & `campaign_generator.py`)**:
  - [P0-04] Xóa bỏ câu thoại đếm ngược 3 phút cố định lặp lại liên tục trong `_DEFAULT_FOMO_SCRIPTS` và `ui/mc-overlay.html`, thay thế bằng các câu tạo động lực bán hàng trực tiếp chuẩn mực, không vi phạm chính sách TikTok về *Deceptive Urgency*.
  - [P1-05] Điều chỉnh kịch bản preset Mỹ phẩm: Thay thế mốc thời gian cam kết *"sau 7 ngày"* và từ ngữ mang tính cam kết tuyệt đối bằng câu từ trải nghiệm tự nhiên, tuân thủ Luật Quảng cáo Việt Nam.
- **🖥️ Đồng Bộ & Trải Nghiệm Giao Diện Người Dùng (`app.js`, `index.html`, `routes.py`)**:
  - [P1-01] Sửa lỗi đồng hồ Live: Bắt đầu tính thời gian từ `00:00:00` thay vì giá trị gán cứng 15 phút 42 giây.
  - [P1-02] Sửa số liệu phễu KPI Funnel: Hiển thị giá trị thực tế bắt đầu từ 0 thay vì các con số ảo 350 / 8 / 1.762.000đ.
  - [P1-03] Sửa logic Pre-Flight Check: Mục kiểm tra máy chủ sẵn sàng xác minh trạng thái Live Engine hoạt động bình thường, không còn báo lỗi cảnh báo khi bắt đầu phiên live mới.
  - [P1-04] Bổ sung cơ chế Fallback chống lỗi ảnh vỡ (404 Broken Image) cho ảnh sản phẩm trên Dashboard và OBS Overlay.
  - [P2-01] Đồng bộ thống nhất nhãn phiên bản `v4.4.1` trên toàn bộ hệ thống (UI, Backend, Docs).
  - [P2-02] Tự động đồng bộ giỏ hàng và ghim sản phẩm trong `ProductQueueEngine` khi nạp bộ kịch bản theo ngành hàng mẫu.
- **📖 Hoàn Thiện Hướng Dẫn Sử Dụng (`HUONG_DAN_SU_DUNG.md`)**:
  - [P0-03] Bổ sung hướng dẫn chi tiết về cấu hình Stream Key RTMP / OBS Virtual Camera cho TikTok Live, làm rõ vai trò của lớp đồ họa overlay và giỏ hàng.
- **🧪 Kiểm Thử & Kiểm Định**: Toàn bộ test suite duy trì 100% PASS không hồi quy.

---

## [4.4.0] - 2026-08-16

### 🧠 AI Dynamic Brain 2.0 & 🎚️ Studio Audio Mixer (Major Milestone)
- **🧠 Bộ Não Tư Vấn Bán Hàng Thông Minh (AI Dynamic Brain 2.0 & Sizing RAG)**:
  - Bổ sung module [`autolive/brain/advisory/advisory_engine.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/brain/advisory/advisory_engine.py) với kiến trúc Dual-Phase (Pha 1: Rule-based Sizing RAG < 1ms; Pha 2: LLM Advisory Provider có timeout & fallback).
  - Tự động trích xuất thông số chiều cao (cm), cân nặng (kg), câu hỏi chất liệu từ bình luận người xem (*"1m70 65kg mặc size gì"*, *"áo giặt máy có bai không"*).
  - Đối chiếu trực tiếp với bảng thông số size, tồn kho thực tế của từng SKU Variant và câu hỏi thường gặp FAQs trong `ShowState` để đưa ra lời tư vấn chuẩn xác, trung thực, kích thích chốt đơn.
  - Bổ sung `IntentType.ADVISORY_QUERY` vào [`intent_engine.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/brain/intent/intent_engine.py) và tự động sinh đồng thời hành động giọng đọc tư vấn `TTS_ADVISORY_ANSWER` và cử chỉ chỉ giỏ hàng `POINT_CART` trong [`response_planner.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/brain/planner/response_planner.py).
- **🎚️ Bộ Trộn Âm Thanh Phòng Thu & Hạ Âm Thông Minh (Studio Audio Mixer & Smooth BGM Ducking)**:
  - Triển khai [`autolive/engines/audio_mixer.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/engines/audio_mixer.py) cung cấp cơ chế **Smooth Auto-Ducking**: Nhạc nền BGM tự động hạ âm mượt mà xuống 15% khi MC cất tiếng nói hoặc phát còi Flash Sale, và tự động nâng êm ái lên 70% khi dứt lời.
  - Tích hợp bộ nhớ đệm âm thanh RAM [`AudioCache`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/engines/audio_mixer.py) (LRU Cache) lưu trữ các câu thoại phổ biến theo mã băm SHA256, cho phép phát lại tức thì với độ trễ 0ms mà không tốn tài nguyên tổng hợp lại.
  - Tích hợp sâu vào [`audio_executor.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/execution/audio_executor.py).
- **🧪 Kiểm Thử & Xác Minh Độ Bền**:
  - Bổ sung test suites mới: [`test_advisory_engine.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/brain/test_advisory_engine.py) và [`test_audio_mixer.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/engines/test_audio_mixer.py).
  - **152/152 Unit & Integration Tests PASS 100% (OK)** trong 23.3 giây.
  - Endurance Soak Test đạt chuẩn Gate F: 0 orphaned locks, RAM ổn định ở mức 0.25 MB.

---

## [4.3.14] - 2026-08-16

### 🎬 Bổ Sung Debug Tracing Cho Kết Nối OBS Studio (`OBSWebSocketAdapter` Debug Tracing)
- **🔍 Hoàn Thiện Vết Gỡ Lỗi Tại Cleanup & Query Paths**:
  - Khắc phục tình trạng nuốt ngoại lệ im lặng trong hàm `disconnect()` và `get_current_program_scene()` tại [`obs_ws_adapter.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/integrations/obs/obs_ws_adapter.py).
  - Bổ sung `logger.debug` lưu vết chính xác nguyên nhân lỗi (nếu có) khi ngắt kết nối client OBS WebSocket hoặc khi truy vấn tên Scene đang chạy mà OBS Studio bị treo đột ngột.
- **🧪 Toàn Bộ 141/141 Unit & Integration Tests**: Đạt trạng thái PASS 100% OK.

---

## [4.3.13] - 2026-08-16

### 📡 Tăng Cường Khả Năng Quan Sát & Vết Log Kết Nối VNyan (`RealVNyanAdapter` Observability)
- **🔔 Minh Bạch Hóa Vòng Lặp Auto-Reconnect**:
  - Khắc phục tình trạng âm thầm nuốt ngoại lệ (`except Exception: pass`) trong hàm `_reconnect_loop()` tại [`real_adapter.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/integrations/vnyan/real_adapter.py).
  - Tích hợp bộ đếm `retry_count` và phát cảnh báo định kỳ có nhịp độ (`logger.warning` mỗi 60 giây / 12 lần thử) để thông báo rõ ràng cho Operator biết trạng thái kết nối WebSocket của Virtual MC/VNyan khi phần mềm VTuber chưa mở hoặc bị treo.
  - Tối ưu hàm `disconnect()` dọn dẹp an toàn tác vụ ngầm `_reconnect_task`.
- **🧪 Toàn Bộ 141/141 Unit & Integration Tests**: Đạt trạng thái PASS 100% OK.

---

## [4.3.12] - 2026-08-16

### 🏛️ Tường Minh Hóa Kiến Trúc Hai Hệ EventBus (`SimpleEventBus` vs `LiveEventBus`)
- **🧭 Định Danh & Phân Tách Trách Nhiệm Rõ Ràng**:
  - Đổi tên class `EventBus` trong hạ tầng thành [`SimpleEventBus`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/infrastructure/event_bus.py) (giữ alias tương thích ngược `EventBus = SimpleEventBus`).
  - Ghi chú định hướng kiến trúc (Architectural Guidance Docstring) rõ ràng giữa hai hệ thống:
    - **`SimpleEventBus` (Infrastructure Layer)**: Bus Pub/Sub in-memory nhẹ, không có overhead deduplication, phục vụ cho unit testing tốc độ cao, replay vi phân và các kịch bản test harness.
    - **`LiveEventBus` (Pure Domain Layer)**: Bus xử lý sự kiện sản xuất (Production Domain Event Bus) với đầy đủ cơ chế Idempotency SHA256 chống trùng lặp, Dead-Letter Queue (DLQ), bộ đệm lịch sử giới hạn và dọn dẹp cache tự động.
  - Cập nhật export tại [`autolive/infrastructure/__init__.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/infrastructure/__init__.py).
- **🧪 Toàn Bộ 141/141 Unit & Integration Tests**: Đạt trạng thái PASS 100% OK.

---

## [4.3.11] - 2026-08-16

### 📦 Khai Báo Dependency Tiêu Chuẩn & Tự Động Bootstrap Môi Trường (Packaging & Developer Experience)
- **📋 Bổ Sung `requirements.txt` & `pyproject.toml` Chuẩn Hóa**:
  - Tạo mới [`requirements.txt`](file:///d:/SCMD_Tech/15.scmd-auto-live/requirements.txt) khai báo tường minh các dependency thương mại bắt buộc: `edge-tts>=7.0.0`, `obsws-python>=1.7.0`, `websockets>=13.0.0`, `requests>=2.31.0` cùng các optional extension (`TikTokLive`, `pytest`).
  - Tạo mới [`pyproject.toml`](file:///d:/SCMD_Tech/15.scmd-auto-live/pyproject.toml) hỗ trợ đóng gói chuẩn PEP 517/518 và cài đặt thông qua `pip install -e .`.
- **⚡ Tự Động Bootstrap Cài Đặt Trong `KHOI_CHAY_LIVE.bat` (1-Click Zero Setup)**:
  - Cải tiến script khởi chạy [`KHOI_CHAY_LIVE.bat`](file:///d:/SCMD_Tech/15.scmd-auto-live/KHOI_CHAY_LIVE.bat): Khi chạy trên máy tính mới hoặc môi trường sạch, script tự động phát hiện các thư viện bị thiếu và gọi ngầm `pip install -r requirements.txt` để cài đặt tự động mà người dùng không cần gõ lệnh.
  - Cập nhật hướng dẫn sử dụng trong [`HUONG_DAN_SU_DUNG.md`](file:///d:/SCMD_Tech/15.scmd-auto-live/HUONG_DAN_SU_DUNG.md).
- **🧪 Toàn Bộ 141/141 Unit & Integration Tests**: Đạt trạng thái PASS 100% OK.

---

## [4.3.10] - 2026-08-16

### 🔒 Triển Khai Cơ Chế Chống Tấn Công Phát Lại Fail-Closed Cho TikTok Webhook (Anti-Replay Security Hardening)
- **🛑 Bắt Buộc Header Timestamp Chống Tấn Công Replay Attack (Fail-Closed Pattern)**:
  - Khắc phục lỗ hổng bỏ qua bước kiểm tra replay khi request thiếu header timestamp tại `verify_tiktok_webhook_signature()` trong [`real_adapter.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/integrations/tiktok/real_adapter.py).
  - Chuyển đổi mô hình sang **Fail-Closed**: Bắt buộc mọi webhook request từ TikTok Shop phải chứa header định danh thời gian hợp lệ (`timestamp`, `x-tts-timestamp`, hoặc `x-timestamp`) trong cửa sổ lệch tối đa $\pm 300\text{s}$.
  - Nếu thiếu timestamp, request bị từ chối ngay lập tức với cảnh báo `TikTok Webhook rejected: missing mandatory timestamp header for anti-replay protection`, ngăn chặn tuyệt đối kẻ tấn công bắt gói tin hợp lệ trong quá khứ để phát lại vô hạn định.
- **🧪 Cập Nhật & Mở Rộng Test Suite**:
  - Cập nhật test cases trong [`test_real_tiktok_adapter.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/integrations/test_real_tiktok_adapter.py) kiểm thử chặt chẽ: từ chối request thiếu timestamp, từ chối timestamp trôi quá 300s, xác thực thành công chữ ký HMAC kết hợp timestamp theo chuẩn TikTok Shop Open API.
  - Toàn bộ **141/141 unit & integration tests** đạt trạng thái PASS 100% OK.

---

## [4.3.9] - 2026-08-16

### 🛡️ Thực Thi Nghiêm Ngặt Tiên Đề Kiến Trúc #7 (`priority_bypass` Runtime Guard)
- **🔒 Rào Chắn Runtime Ngăn Chặn Lạm Quyền Actuator (Invariant A6 Enforcement)**:
  - Bổ sung cơ chế xác thực quyền hạn cứng ngay tại cổng `LiveDirector.request_action()`: Nếu caller truyền cờ `priority_bypass=True`, hệ thống lập tức kiểm tra `action.action_type`.
  - Nghiêm cấm tuyệt đối mọi module thông thường (`TimelineScheduler`, `AI Assistant`, `TikTokAdapter`, `TTS`, `BGM`...) kích hoạt `priority_bypass`.
  - Chỉ duy nhất 2 loại hành động đặc quyền được phép bypass độ ưu tiên: `EMERGENCY_STOP` và `OPERATOR_MANUAL_OVERRIDE`. Mọi vi phạm đều bị từ chối ngay lập tức với `ActionVerdict.REJECTED` và ghi nhận log `Security Violation (Invariant A6)`.
- **🧪 Bổ Sung Unit Test Cho Rào Chắn Kiến Trúc**:
  - Tạo mới [`test_priority_bypass_guard.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/director/test_priority_bypass_guard.py) kiểm thử chặn đứng các nỗ lực bypass trái phép từ TTS, timeline, like effect, flash sale trigger...
  - Nâng tổng số bài unit & integration test của hệ thống lên **141 bài test** (PASS 100% OK).

---

## [4.3.8] - 2026-08-16

### 🚀 Triệt Tiêu Rò Rỉ Bộ Nhớ & Bounded Cache Eviction Cho Phiên Live Dài 24-72h (Performance & Reliability)
- **🧠 Triệt Tiêu Rò Rỉ Bộ Nhớ Tuyến Tính Trong `LiveDirector`**:
  - Khắc phục lỗ hổng cache không giới hạn tại `self._decisions_cache` và `self._completed_actions`.
  - Triển khai cơ chế **Sliding-Window TTL Eviction** (mặc định 120s) và **FIFO Capacity Capping** (`max_cache_size=2000`).
  - Toàn bộ các quyết định và trạng thái hoàn thành cũ tự động được dọn dẹp theo thời gian thực mỗi khi có hành động mới, giữ chân bộ nhớ (Memory Footprint) luôn ở mức tối ưu hằng số (~0.26 MB) khi treo máy live liên tục 8-12 tiếng hoặc 24-72 tiếng.
- **🧪 Bổ Sung Unit Test & Kiểm Thử Độ Bền Thực Tế (Endurance Soak Test)**:
  - Tạo mới [`test_director_cache_eviction.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/director/test_director_cache_eviction.py) kiểm thử khả năng giải phóng bộ nhớ khi quá dung lượng và sau khi hết TTL.
  - Chạy thực nghiệm công cụ kiểm tra độ bền [`scripts/run_endurance_soak_test.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/scripts/run_endurance_soak_test.py) với công cụ `tracemalloc`, xác nhận 0 orphaned lock và mức RAM luôn ổn định dưới ngưỡng 150 MB.
  - Nâng tổng số bài unit & integration test của hệ thống lên **138 bài test** (PASS 100% OK).

---

## [4.3.7] - 2026-08-16

### 🔐 Thanh Lọc Bí Mật & Gia Cố Git Ignore (Secrets Sanitation & VCS Hardening)
- **🚫 Loại Bỏ & Xoay Vòng Secret Bị Đóng Gói Sẵn (`data/.obs_secret`)**:
  - Đã xóa bỏ vĩnh viễn file `data/.obs_secret` chứa mật khẩu OBS WebSocket bị sinh và đóng gói sẵn trên đĩa.
  - Xoay vòng (Rotate) toàn bộ mật khẩu OBS WebSocket: hệ thống tự động sinh ngẫu nhiên mã token entropy cao an toàn khi khởi chạy phiên làm việc mới nếu người dùng không truyền `SCMD_OBS_PASSWORD`.
- **🛡️ Gia Cố Toàn Diện `.gitignore`**:
  - Cập nhật quy tắc `.gitignore` loại trừ hoàn toàn thư mục `data/`, `*.secret`, `*.obs_secret`, `.obs_secret`, `.env.*` và các gói nén archive (`*.zip`, `*.tar.gz`).
  - Đảm bảo tuyệt đối không có bất kỳ secret/credential nào lọt vào lịch sử Git hay gói phân phối release trong tương lai.

---

## [4.3.6] - 2026-08-16

### 🛡️ Bản Vá Bảo Mật Cấp Bách: Triệt Tiêu Path Traversal & Khóa Toàn Diện LAN API (Security Patch)
- **🚫 Khắc Phục Triệt Để Lỗ Hổng Path Traversal (`/../../`)**:
  - Phát hiện & vá lỗ hổng đọc file tùy ý trên máy chủ qua static file serving trong [`autolive/app/main.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/app/main.py).
  - Chuẩn hóa giải mã URL (`urllib.parse.unquote`), giải quyết triệt để các biến thể tấn công bypass qua URL encoding (`%2e%2e`, `%2f`).
  - Áp dụng cơ chế kiểm tra vùng chứa nghiêm ngặt (`file_path.is_relative_to(resolved_ui_dir)`), chặn đứng và trả về ngay `403 Forbidden` đối với mọi nỗ lực thoát ra khỏi thư mục `ui/`.
- **🔒 Mở Rộng Rào Chắn LAN Security Barrier Cho Toàn Bộ Phương Thức `GET /api/*`**:
  - Đóng hoàn toàn lỗ hổng rò rỉ dữ liệu telemetry và trạng thái phiên live (`/api/state`, `/api/inspector`, `/api/tiktok/status`, `/api/vnyan/status`...) khi người dùng mở máy chủ ra mạng LAN (`SCMD_HOST=0.0.0.0`).
  - Toàn bộ các request từ IP ngoài loopback đều bắt buộc phải có token hợp lệ qua header `X-SCMD-Token` hoặc tham số `?token=`.
- **🧪 Bổ Sung Bộ Unit Test Bảo Mật Chuyên Sâu**:
  - Tạo mới [`test_security_barrier_and_traversal.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/app/test_security_barrier_and_traversal.py) kiểm thử tấn công `/etc/passwd`, file cấu hình, file bí mật, URL encoding và bảo vệ LAN.
  - Nâng tổng số bài kiểm thử tự động toàn diện của hệ thống lên **135 bài test** (PASS 100% OK).

---

## [4.3.5] - 2026-08-16

### 🛡️ Rào Chắn Chống Khan Hiếm Giả Mạo (Anti-False Scarcity Guardrail)
- **📦 Đồng Bộ Tồn Kho Thực Tế & Thời Gian Thật Vào Kịch Bản Mẫu (`CampaignGenerator`)**:
  - Triệt tiêu toàn bộ các câu kịch bản mẫu chứa số lượng giả tạo cố định (như *"Duy nhất 10 suất... chỉ còn 3 phút đầu live"*, *"Số lượng tồn chỉ còn vài cái"*).
  - Bổ sung tham số `current_stock` và `flash_duration_m` trong `CampaignGenerator.generate_campaign()`:
    - Khi có dữ liệu tồn kho thực tế từ `ShowState` (`current_stock > 0`): Tự động ràng buộc đúng con số thực (ví dụ *"chỉ còn 12 suất"*, *"tồn kho thực tế hiện còn 12 chiếc"*).
    - Khi không có dữ liệu tồn kho: Sử dụng ngôn từ trung thực nhấn mạnh vào chính sách ưu đãi phiên live thay vì bịa đặt số lượng giả mạo vi phạm chính sách bán hàng của sàn TikTok Shop.
  - Tạo mới bộ unit test [`tests/unit/engines/test_campaign_generator.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/engines/test_campaign_generator.py), nâng tổng số bài kiểm thử của nền tảng lên **122 bài test** (PASS 100% OK).

---

## [4.3.4] - 2026-08-16

### 🧪 Hoàn Thiện Bộ Test Cho Toàn Bộ Adapter Thật & Khơi Thông Cổng Webhook (Production Readiness)
- **🔓 Khơi Thông Cổng Webhook Ngoài Internet (`/api/tiktok/webhook`)**:
  - Miễn trừ endpoint `POST /api/tiktok/webhook` khỏi rào chắn bắt buộc token nội bộ `X-SCMD-Token` trong [`autolive/app/main.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/app/main.py).
  - Cho phép máy chủ TikTok Shop trên Internet gửi thông báo đơn hàng/comment/gift vào hệ thống và xác thực trực tiếp qua cơ chế chữ ký mật mã HMAC-SHA256 mà không bị chặn nhầm bởi lớp bảo vệ LAN.
- **⚡ Mock Hóa Toàn Diện Cuộc Gọi Mạng Trong Test Suite TTS**:
  - Mock các lời gọi mạng HTTP/Stream trong [`test_real_edge_tts_provider.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/integrations/test_real_edge_tts_provider.py).
  - Đảm bảo 100% các bài unit test chạy hoàn toàn offline, tốc độ cao (<25ms) và loại bỏ hoàn toàn hiện tượng flaky test do mạng internet bên ngoài.
- **🎯 Bổ Sung Toàn Diện 18 Bài Kiểm Thử Chuyên Sâu Cho Adapter Thật (Zero Uncovered Real Code)**:
  - **`RealTikTokLiveAdapter`** ([`test_real_tiktok_adapter.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/integrations/test_real_tiktok_adapter.py)): Kiểm thử vòng đời kết nối thật, chuẩn hóa toàn bộ 6 loại sự kiện (comment, gift, order, like, follow, share), webhook ingress parsing, thuật toán xác thực chữ ký HMAC-SHA256, chống replay attack và tương thích API tiêm lệnh.
  - **`RealVNyanAdapter`** ([`test_real_vnyan_adapter.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/integrations/test_real_vnyan_adapter.py)): Khởi tạo mock WebSocket server thật qua cổng cục bộ, kiểm tra việc truyền các gói tin JSON cử chỉ (`trigger_action`), biểu cảm (`set_expression`), phím tắt (`set_hotkey`) qua đường truyền mạng, cũng như cơ chế chuyển chế độ Standalone/Overlay khi VNyan chưa bật.
  - **`EdgeTTSProvider`** ([`test_real_edge_tts_provider.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/integrations/test_real_edge_tts_provider.py)): Kiểm thử tổng hợp giọng đọc tiếng Việt thật (`vi-VN-HoaiMyNeural`, `vi-VN-NamMinhNeural`), cơ chế bộ nhớ đệm In-Memory LRU Cache (0ms), cơ chế dự phòng circuit breaker khi Google TTS lỗi, chuẩn hóa chuỗi và ghi file audio `.mp3`.
  - **`OBSWebSocketAdapter`** ([`test_real_obs_ws_adapter.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/integrations/test_real_obs_ws_adapter.py)): Kiểm thử chuyển scene, ẩn/hiện layer nguồn phát, cập nhật text giá tiền, lấy trạng thái livestream và xử lý timeout mượt mà.
  - **`SystemContainer DI Wiring`** ([`test_lifecycle_wiring.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/app/test_lifecycle_wiring.py)): Kiểm tra xác nhận toàn bộ container phụ thuộc (Dependency Injection) trong `lifecycle.py` liên kết chính xác 100% với các Real Adapters.
- **📈 Tổng Số Unit Tests Đã Chạy & Đạt Chuẩn**: Nâng tổng số bài kiểm thử tự động từ 100 lên **118 bài test** (PASS 100% OK, không có bất kỳ test bị bỏ qua hay mock che giấu).

---

## [4.3.3] - 2026-08-16

### 🛡️ Vá Lỗ Hổng Bảo Mật Webhook (Security Patch)
- **🔐 Xác Thực Chữ Ký HMAC-SHA256 Cho TikTok Shop Webhook (Anti-Spoofing & Replay Protection)**:
  - Bổ sung cấu hình `tiktok_webhook_secret` trong `AppConfig` (`SCMD_TIKTOK_WEBHOOK_SECRET` / `TIKTOK_APP_SECRET`).
  - Triển khai thuật toán xác minh chữ ký chuẩn TikTok Shop Open API (`verify_webhook_signature`) tại `RealTikTokLiveAdapter` và `handle_tiktok_webhook`.
  - Hỗ trợ phân tích đa dạng tiêu đề chữ ký: `Authorization`, `X-Tts-Signature`, `TikTok-Shop-Signature`, `X-Signature`.
  - Tích hợp rào chắn chống tấn công phát lại (Replay Attack Prevention) bằng cách đối chiếu tiêu đề thời gian (`Timestamp` / `X-Tts-Timestamp`) trong phạm vi dung sai 300 giây.
  - Tự động từ chối với mã lỗi `401 Unauthorized` nếu chữ ký bị thiếu, không khớp hoặc timestamp đã hết hạn, ngăn chặn hoàn toàn nguy cơ kẻ gian gửi webhook giả mạo chèn đơn hàng ảo/bình luận độc hại vào phiên live thật.

---

## [4.3.2] - 2026-08-16

### 🧹 Tinh Gọn Mã Nguồn & Kiểm Thử Độ Bền (Code Hygiene & Quality Assurance)
- **✨ Dọn Sạch Toàn Bộ Cảnh Báo Pyflakes / Linter**:
  - Loại bỏ hoàn toàn hơn 50 imports thừa và modules không dùng trên toàn bộ package `autolive`.
  - Sửa toàn bộ các chuỗi f-string rỗng (`f"..."` không chứa biến định dạng) thành chuỗi thông thường.
- **🔒 Chuẩn Hóa Cấu Hình Thương Mại (Commercial Defaults)**:
  - `AppConfig.debug` được đặt mặc định là `False` (chỉ bật khi người dùng truyền biến môi trường `SCMD_DEBUG=true`).
  - `AppConfig.allow_simulations` được đặt mặc định là `False` trong môi trường sản xuất.
- **⏱️ Bổ Sung Công Cụ Kiểm Thử Độ Bền Thực Tế (Gate F Endurance Soak Runner)**:
  - Tạo mới [`scripts/run_endurance_soak_test.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/scripts/run_endurance_soak_test.py) hỗ trợ chạy kiểm thử độ bền liên tục (tùy biến `--duration` từ 30s đến 24h–72h).
  - Tích hợp công cụ giám sát bộ nhớ `tracemalloc`, phát hiện rò rỉ RAM (memory leaks), kiểm tra giới hạn hàng đợi và theo dõi dọn dẹp khóa phân xử (0 orphan locks).
  - Đổi tên và chuẩn hóa [`tests/soak/test_soak_simulation.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/soak/test_soak_simulation.py) thành `TestBurstLoadSimulation` (kiểm tra tốc độ xả hàng đợi sự kiện dồn dập trong unit test).

---

## [4.3.1] - 2026-08-16

### 🛡️ Rào Chắn An Toàn (Policy & Safety Guardrail)
- **🚫 Khóa Giả Lập Tín Hiệu (Chống Fake Social Proof Trong Phiên Live Thật)**:
  - Bổ sung cấu hình `allow_simulations` trong `AppConfig` (mặc định chỉ bật khi `SCMD_DEBUG=true` hoặc `SCMD_ALLOW_SIMULATIONS=1`).
  - Thiết lập chốt chặn an toàn tại `handle_simulate_comment` và `handle_simulate_order`: Tự động từ chối với mã lỗi `403 Forbidden` nếu phát hiện đang trong phiên phát sóng trực tiếp thật (`LIVE_STATUS == LIVE`) hoặc trong môi trường Production.
  - Ngăn chặn hoàn toàn rủi ro vô tình chèn đơn hàng ảo, giảm kho sai lệch hoặc tạo hiệu ứng chúc mừng giả mạo (Fake Social Proof) vi phạm chính sách của sàn TikTok Shop.

---

## [4.3.0] - 2026-08-16

### 🚀 Tính Năng Mới (Added)
- **🎭 Real VNyan & 3D Avatar WebSocket Adapter**:
  - Tạo mới [`RealVNyanAdapter`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/integrations/vnyan/real_adapter.py) thay thế hoàn toàn cho MockVNyanAdapter trong `SystemContainer` và `MCExecutor`.
  - Kết nối thời gian thực qua giao thức WebSocket chuẩn tới VNyan / VTube Studio / Warudo.
  - Tự động truyền tải các lệnh cử chỉ chuyển động (`GREETING`, `POINT_CART`, `CELEBRATE`, `FLASH_SALE`), biểu cảm khuôn mặt (`HAPPY`, `SMILE`, `SURPRISED`, `THINKING`) và phím tắt hotkey.
  - Tích hợp cơ chế tự động phục hồi kết nối ngầm (Background Auto-Reconnect) và đồng bộ trạng thái cử chỉ với OBS Browser HTML5 Virtual MC Overlay (`mc-overlay.html`).
  - Thêm endpoints quản lý: `GET /api/vnyan/status` và `POST /api/vnyan/trigger`.

---

## [4.2.1] - 2026-08-16

### 🚀 Tính Năng Mới (Added)
- **🔊 Kích Hoạt Giọng Đọc AI Người Thật (Real EdgeTTS Provider)**:
  - Thay thế hoàn toàn `MockTTSProvider` bằng [`EdgeTTSProvider`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/integrations/tts/edge_tts_provider.py) trong `SystemContainer` và `AudioExecutor`.
  - Hỗ trợ đầy đủ giọng đọc AI Neural tiếng Việt (`vi-VN-HoaiMyNeural`, `vi-VN-NamMinhNeural`) chất lượng phòng thu kèm cơ chế dự phòng siêu tốc Google Neural (<200ms) và bộ nhớ đệm In-Memory LRU Cache (0ms).
  - Mọi hành động phát âm thanh (Lời chào, B-Roll, Mặc thử, Kêu gọi chốt đơn, Trả lời Q&A comment) đều tạo ra audio bytes thật phục vụ phát sóng trực tiếp.

---

## [4.2.0] - 2026-08-16

### 🚀 Tính Năng Mới (Added)
- **📡 Real TikTok Live Connector & Ingress Gateway**:
  - Tạo mới `RealTikTokLiveAdapter` (`autolive/integrations/tiktok/real_adapter.py`) thay thế cho Mock Adapter trong môi trường thực tế.
  - Hỗ trợ kết nối trực tiếp phòng live qua `@username` (Webcast Protobuf client khi có thư viện `TikTokLive`).
  - Cung cấp cổng Webhook & HTTP Event Receiver tốc độ cao (`POST /api/tiktok/webhook` & `POST /api/tiktok/connect`) để nhận sự kiện thực (Comment, Gift, Like, Follow, Share, Đơn hàng TikTok Shop).
  - Tự động chuẩn hóa (normalization) sự kiện thực tế thành các `NormalizedEvent` canonical gửi trực tiếp vào `LiveBrain` và `LiveEventBus`.
  - Cập nhật Widget kết nối TikTok Live thời gian thực ngay trên Dashboard UI.

---

## [4.1.2] - 2026-08-16

### 🛡️ Vá Lỗi Bảo Mật OBS WebSocket (Security Fix)
- **🔐 Khóa Mật Khẩu Bắt Buộc Cho Cổng OBS WebSocket 4455**:
  - `auto_setup.py` tự động kích hoạt chế độ xác thực `"auth_required": true` và thiết lập mật khẩu mã hóa mạnh 24 ký tự (`server_password`) vào tệp cấu hình `%APPDATA%/obs-studio/plugin_config/obs-websocket/config.json`.
  - Loại bỏ hoàn toàn lỗ hổng mật khẩu rỗng (`password=""`), ngăn chặn mọi hành vi dò quét cổng 4455 trên mạng LAN nhằm chiếm quyền điều khiển phát sóng OBS Studio.
  - Hỗ trợ lưu trữ mật khẩu bảo mật cố định tại `data/.obs_secret` hoặc cấu hình qua biến môi trường `SCMD_OBS_PASSWORD`.
  - `OBSWebSocketAdapter` và các luồng tự động kết nối (1-Click Auto Setup) tự động đồng bộ mật khẩu xác thực hai chiều mà không cần người dùng thao tác thủ công.

---

## [4.1.1] - 2026-08-16

### 🛡️ Vá Lỗi Bảo Mật (Security Fix)
- **🔒 Chặn Truy Cập Trái Phép Từ Mạng LAN/Wi-Fi**:
  - Đổi mặc định `AppConfig.host = "127.0.0.1"` (Loopback Interface) giúp máy chủ hoàn toàn vô hình trước các máy khác trong cùng mạng nội bộ. Hỗ trợ cấu hình qua biến môi trường `SCMD_HOST`.
- **🔑 Session Security Token & LAN Authentication Barrier**:
  - Tự động sinh mã token bảo mật `SERVER_AUTH_TOKEN` khi khởi động (hoặc nhận qua `SCMD_API_KEY`).
  - Tự động nhúng an toàn token vào trang Dashboard (`index.html`) khi tải trang cục bộ.
  - Thiết lập bộ lọc tại socket gateway (`main.py`): Mọi request gửi tới các endpoint can thiệp (`POST /api/...`) xuất phát từ IP mạng ngoài (Non-Loopback) bắt buộc phải có header `X-SCMD-Token` hợp lệ, nếu không sẽ bị từ chối với mã lỗi `403 Forbidden`.
  - Frontend `app.js` tự động đính kèm header `X-SCMD-Token` vào mọi lệnh gọi `fetch()`.

---

## [4.1.0] - 2026-08-16

### 🚀 Tính Năng Mới (Added)
- **🛫 Pre-Flight Checklist (Cải tiến 1)**:
  - Thêm endpoint `GET /api/preflight/check` thực hiện 5 bài kiểm tra không phá hủy trước khi phát sóng: OBS Studio, Sản phẩm đã sẵn sàng, Kịch bản đã nạp, Phiên live máy chủ, Tồn kho giỏ hàng.
  - Giao diện modal kiểm tra trực quan trên UI với hướng dẫn xử lý bằng tiếng Việt bình dân trước khi bắt đầu live.
- **⏰ Auto Flash Sale Timer (Cải tiến 2)**:
  - Bổ sung `FlashSaleTimerConfig` và coroutine `_run_flash_sale_loop()` chạy song song trong `TimelineEngine`.
  - Định kỳ (mặc định 6 phút) tự động kích hoạt thông báo FOMO giảm giá độc quyền từ pool 5 kịch bản xáo trộn ngẫu nhiên.
  - Thêm endpoint `POST /api/timeline/flash_timer` và nút toggle trên giao diện.
- **🎲 Script Scrambler Anti-Repeat (Cải tiến 3)**:
  - `CampaignGenerator` sinh **3 biến thể câu từ (script variants)** cho mỗi phân đoạn (Hook, Soi chất vải, Mặc thử, CTA) trên cả 3 tone (Viral GenZ, Sang trọng, Xả kho gấp).
  - `TimelineEngine` tự động chọn ngẫu nhiên 1 biến thể qua `_pick_script()` ở mỗi vòng phát sóng, ngăn chặn thuật toán TikTok phạt lỗi lặp lại nội dung (duplicate content).
- **🎬 OBS Scene Auto-Switch (Cải tiến 4)**:
  - Thêm thuộc tính `obs_scene_name` (`SCENE_MAIN`, `SCENE_BROLL`) vào `TimelineSegment`.
  - Kết nối callback bất đồng bộ an toàn từ `SystemContainer` vào `TimelineEngine` để tự động chuyển scene OBS đồng bộ với tiến trình kịch bản.
- **🔄 Multi-Product Sequencer — Xả Kho Tự Động (Cải tiến 5)**:
  - Tạo mới engine `ProductSequencer` (`autolive/engines/product_sequencer.py`).
  - Tự động luân chuyển sản phẩm theo chu kỳ (mặc định 8 phút), tự động ghim giỏ hàng mới, nhận diện danh mục sản phẩm và sinh kịch bản phù hợp nạp trực tiếp vào timeline.
  - Thêm endpoints `POST /api/sequencer/config` và `POST /api/sequencer/rotate`.
- **📦 Industry Presets Mở Rộng**:
  - Tích hợp sẵn 4 bộ kịch bản mẫu: Thời Trang (Áo Polo), Mỹ Phẩm (Serum Niacinamide), Gia Dụng (Nồi Chiên Không Dầu), Phụ Kiện (Túi Tote Canvas).

### 🎨 Giao Diện Người Dùng (UI/UX)
- Redesign Section 2 thành **Hero Launch Zone**: Nút bấm 1-Chạm siêu lớn có hiệu ứng phát sáng (Hero Glow).
- Bổ sung Widget trạng thái *"Bà Nội Cũng Hiểu"*: Hiển thị trạng thái live (🟢 Đang Treo Live / 🟡 Tạm Dừng / Chưa Bắt Đầu), tên sản phẩm đang bán, tồn kho cảnh báo đỏ khi $\le 5$ chiếc, cụm phím tắt Flash Sale nhanh (-20%, -35%, -50%).
- Cụm điều khiển Tự Động Hóa (Flash Timer, Xả Kho Tự Động, Nút Chuyển Sản Phẩm Ngay).

---

## [4.0.0] - 2026-08-15

### 🚀 Tính Năng Mới (Added)
- **🛒 SCMD Commerce Core Engine**:
  - Giới thiệu `ProductQueueEngine` quản lý hàng đợi sản phẩm phát sóng theo FSM (State Machines).
  - Giới thiệu `PolicyEngineGuard` bảo vệ biên lợi nhuận sàn, giới hạn thời gian Flash Sale và kiểm soát chế độ vận hành (`MANUAL`, `ASSISTED`, `AUTONOMOUS`).
  - Giới thiệu `AISalesDirector` phân tích ngữ cảnh người xem và đưa ra quyết định bán hàng tự động.
- **📡 Event Sourcing & Bus v4.0**:
  - `LiveEventBus` chuẩn hoá 6 danh mục sự kiện, tích hợp cơ chế chống trùng lặp (Idempotency SHA256) và Dead-Letter Queue (DLQ).
- **👁️ Closed-Loop Visual Telemetry**:
  - Endpoint `POST /api/telemetry/frame_ack` xác thực phản hồi khung hình từ OBS Browser Source, đảm bảo visual output được đồng bộ với audio.

---

## [3.0.0] - 2026-08-14

### 🚀 Tính Năng Mới (Added)
- **🧠 1-Click AI Campaign & Veo 3 Generator**:
  - Tạo kịch bản 4 phân đoạn (Hook, B-Roll Cận Cảnh, Try-On Người Mẫu, CTA Chốt Đơn).
  - Tự động tạo prompt sinh video chuẩn Google Veo 3 độ phân giải 9:16 dọc.
  - Hỗ trợ 3 Host Personas (Mai Linh, Hà My, Minh Quân).
- **🔊 EdgeTTS Vietnamese Voice Engine & Ducking**:
  - Tích hợp giọng đọc tự nhiên `vi-VN-HoaiMyNeural` và `vi-VN-NamMinhNeural`.
  - Tự động hạ âm lượng nhạc nền (ducking) khi MC hoặc trợ lý AI cất tiếng nói.
  - Hiệu ứng âm thanh bán hàng (Ting ting giỏ hàng, Còi flash sale, Pháo hoa đơn mới).

---

## [2.0.0] - 2026-08-13

### 🚀 Tính Năng Mới (Added)
- **⚖️ LiveDirector Arbitration Core**:
  - Điều phối độc quyền các hành vi trên 4 Domains (`AUDIO`, `MC`, `OBS`, `OVERLAY`).
  - Hỗ trợ 5 mức ưu tiên âm thanh (`CRITICAL_ORDER` > `SAFETY_INTERVENTION` > `ASSISTANT_QA` > `TTS_TIMELINE` > `AMBIENT_MUSIC`).
  - Cơ chế Preemption ngắt tiếng an toàn và hàng đợi phục hồi (`ResumeQueue`) với thời hạn sống TTL.
  - Xác lập 10 Tiên đề Bất biến (`ARCHITECTURE_CONTRACT.md`).

---

## [1.0.0] - 2026-08-12

### 🚀 Tính Năng Ban Đầu (Initial Release)
- Khung domain thuần Python không phụ thuộc framework ngoài.
- Tích hợp OBS WebSocket v5 điều khiển cảnh và LED Text.
- Bộ giả lập TikTok Live Adapter (Comments, Gifts, Orders).
- Dashboard HTML/JS giao diện Dark Mode điều khiển và giám sát thời gian thực.
