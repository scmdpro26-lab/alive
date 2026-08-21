# 📖 HƯỚNG DẪN DÀNH CHO CHỦ SHOP & NHÀ BÁN HÀNG TIKTOK
## Cách Sử Dụng SCMD Auto Live Pro v4.6.0 Trong 3 Bước

> **Triết lý sản phẩm:** *Dành cho người không rành công nghệ — Bấm 1 nút là xong — Treo máy là ra đơn.*

---

### 🌟 BƯỚC 1: KHỞI ĐỘNG & BẤM BẮT ĐẦU LIVE (DASHBOARD)
* Click đúp chuột vào file: **`KHOI_CHAY_LIVE.bat`**
  - Hệ thống tự động khởi động Live Brain trên `http://localhost:8000`.
* Tại Dashboard chính, bấm nút màu xanh lớn: **`🚀 BẮT ĐẦU TREO LIVE BÁN HÀNG NGAY`**.
  - Hệ thống sẽ **tự động mở trang Studio Setup (`/studio.html`)** để bạn thiết lập kịch bản và video cho buổi live.

---

### 🌟 BƯỚC 2: THIẾT LẬP KỊCH BẢN & VIDEO S-LIVE TRONG STUDIO (`/studio.html`)
* **1. Đồng bộ sản phẩm từ TikTok Shop hoặc chọn mặt hàng:**
  - Nhập tên mặt hàng, giá gốc, % giảm giá hoặc bấm **"1-Click Đồng Bộ TikTok Showcase"**.
* **2. Khóa nhân vật MC S-Live & Tạo Prompt Video Siêu Mẫu (Google Veo 3 / Kling / Sora):**
  - Chọn nhân vật đại diện (Hà My, Mai Linh, Minh Quân, Đức Anh).
  - Bấm **"1-Click Tạo Kịch Bản & Prompt Đồng Bộ"**: Hệ thống sinh ngay 4 kịch bản tiếng Việt ngọt ngào cùng 4 Master Prompt Veo 3 chuẩn vóc dáng siêu mẫu quyến rũ, khóa nhân vật, chặn triệt để chữ và UI rác (`--no_text --no_captions --no_ui...`).
* **3. Kéo thả 4 video thành phẩm vào 4 phân đoạn:**
  - Kéo thả video vào Phân đoạn 1 (Hook), 2 (Cận cảnh), 3 (Mặc thử), 4 (Chốt đơn) $\rightarrow$ Video sẽ **phát ngay lập tức trên màn hình 9:16 Monitor** xem trước.
* **4. Bấm "ÁP DỤNG NGAY VÀO PHÒNG LIVE & KẾT NỐI OBS":**
  - Hệ thống tự động đồng bộ kịch bản và video vào timeline máy chủ, tự động tạo Scene **SCMD_Auto_Live (1080x1920)** trong OBS Studio và chuyển hướng mượt mà về Dashboard chính.

---

### 🌟 BƯỚC 3: PHÁT LUỒNG LÊN OBS & TIKTOK LIVE STUDIO (HỘP THOẠI TỰ ĐỘNG)
* Khi quay về Dashboard, hệ thống tự động mở **Hộp Thoại Hướng Dẫn Kết Nối OBS & TikTok Live Studio**:
  - **Cách 1 (Khuyên dùng - Bật Camera Ảo mượt 100%):**
    1. Trong phần mềm **OBS Studio**, bấm nút **`Start Virtual Camera` (Khởi động Camera ảo)** ở góc dưới bên phải.
    2. Mở phần mềm **TikTok Live Studio** $\rightarrow$ Bấm **Thêm Nguồn (Add Source)** $\rightarrow$ Chọn **Camera** $\rightarrow$ Chọn nguồn **`OBS Virtual Camera`**!
  - **Cách 2 (Dùng Browser Source):**
    - Bấm nút **"Copy Link Overlay"** (`http://localhost:8000/mc-overlay.html`) dán làm nguồn Browser Source trong OBS Studio hoặc TikTok Live Studio.
* **Đồng Bộ Tự Động Khi Ghim Trên TikTok (v4.6.0 Mới Nhất):**
  - Khi bạn bấm **Ghim** sản phẩm bất kỳ trên TikTok Live Studio hoặc App TikTok, S-Live sẽ **tự động nhận diện** và chuyển ngay sang kịch bản 4 phân đoạn, đổi video minh họa trong `data/products_vault/` và điều khiển MC AI giới thiệu đúng sản phẩm vừa ghim.
* **Quy Chuẩn Vùng An Toàn Màn Hình (TikTok Safe-Zone):**
  - Thẻ sản phẩm ghim trên màn hình live được đặt ở **Góc Trên - Phải (`top: 155px; right: 16px`)**, hoàn toàn **né 40% diện tích đáy màn hình** để không bao giờ đè lên dòng bình luận, pop-up Giỏ hàng màu vàng hay nút thả tim/tặng quà của TikTok.

---

### ⚙️ CÁC TÍNH NĂNG TỰ ĐỘNG HÓA THÔNG MINH (v4.6.0):

* **🧠 Bộ Chọn Video Thông Minh Theo Bối Cảnh (Context-Aware Video Selector):**
  - Tự động nhận diện từ khóa của video trong `data/products_vault/<SP>/videos/` để phát đúng bối cảnh cho 4 phân đoạn (Hook $\to$ Cận cảnh $\to$ Mặc thử $\to$ Chốt đơn).
  - Tự động fallback linh hoạt nếu chỉ có 1-2 video hoặc dùng video mẫu chuẩn nếu chưa kịp nạp video.

* **⏰ Flash Sale Timer (Bộ Hẹn Giờ Khuyến Mãi):** 
  - Tự động phát thông báo ưu đãi trực tiếp theo chu kỳ để nhắc nhở người xem bấm vào giỏ hàng chốt đơn.
  - Có thể bật/tắt bất kỳ lúc nào bằng nút **"Flash Timer"**.

* **🔄 Xả Kho Tự Động (Multi-Product Sequencer):** 
  - Bật chế độ này khi bạn có nhiều sản phẩm trong giỏ hàng và muốn đi ngủ hoặc làm việc khác.
  - Cứ sau mỗi chu kỳ (mặc định 8 phút), phần mềm tự động đổi sang sản phẩm kế tiếp trong hàng đợi, tự nạp kịch bản mới và tự đổi thẻ ghim.
  - Muốn đổi sản phẩm ngay lập tức $\rightarrow$ bấm nút **"Chuyển Sản Phẩm Ngay"**.

* **🎲 Chống Quét Lặp Nội Dung (Anti-Repeat Script Scrambler):** 
  - Hệ thống tự động đảo cấu trúc câu và cách mở đầu mỗi vòng phát sóng, giúp luồng live luôn tự nhiên và không bị thuật toán TikTok nhận diện là video phát lặp.

* **🎬 Tự Động Chuyển Cảnh OBS:** 
  - Khi MC chào hỏi hoặc kêu gọi mua hàng $\rightarrow$ OBS tự chuyển cảnh MC toàn màn hình.
  - Khi MC giới thiệu chi tiết chất liệu hoặc người mẫu mặc thử $\rightarrow$ OBS tự chuyển sang video B-Roll cận cảnh.

* **🎵 Studio Audio Mixer & Auto-Ducking:**
  - Nhạc nền tự động hạ âm lượng êm ái khi MC cất tiếng nói và tự động phục hồi khi MC dứt câu.

---

### 💡 CÁC NÚT BẤM NHANH KHI ĐANG LIVE:
* **⚡ Giảm 20% / 🔥 Giảm 35% / 💥 Xả 50%:** Kích hoạt mức giá ưu đãi tức thì trên thẻ sản phẩm.
* **🔔 Ting Ting:** Phát tiếng chuông thu hút người xem nhìn xuống giỏ hàng.
* **⚡ Còi Flash Sale:** Phát hiệu ứng âm thanh cảnh báo deal hời đang mở.
* **🎉 Pháo Hoa Đơn Mới:** Phát nhạc và hiệu ứng pháo hoa chúc mừng khách hàng vừa chốt đơn.
* **🚨 DỪNG KHẨN CẤP:** Nút màu đỏ dừng ngay lập tức toàn bộ âm thanh và kịch bản khi cần can thiệp.
