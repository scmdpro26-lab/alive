# ARCHITECTURE CONTRACT (FROZEN v1.1)

## AI AUTO LIVE COMMERCE PLATFORM
**Version:** 1.1.0 (FROZEN)  
**Status:** BINDING ARCHITECTURAL SPECIFICATION & INVARIANTS  
**Scope:** Core Governance, Domain Modeling, Arbitration, State Ownership & Execution Contracts

---

# 1. CORE ARCHITECTURAL INVARIANTS (CÁC TIÊN ĐỀ BẤT BIẾN)

Toàn bộ lập trình viên và AI Coding Agents khi phát triển hệ thống này bắt buộc phải tuân thủ 10 tiên đề sau mà không có bất kỳ ngoại lệ nào:

1. **`Event ≠ Intent ≠ Action`**
   - **Event** là sự kiện thô nhận từ nền tảng/hệ thống (TikTok, Timer, Manual, System).
   - **Intent** là ý định/ngữ nghĩa được Live Brain rút ra từ Event (có thể 1 Event tạo 0, 1 hoặc nhiều Intent).
   - **Action** là lệnh thực thi cụ thể gửi tới Director (có thể 1 Intent tạo 0, 1 hoặc nhiều ActionRequest cho các actuator khác nhau).

2. **`Live Brain decides WHAT should happen.`**
   - Live Brain chịu trách nhiệm Context, Intent, Response Planning và Policy. Live Brain KHÔNG có quyền tự thực thi hành động hay gọi trực tiếp xuống các Executor.

3. **`LiveDirector decides WHETHER it may happen NOW.`**
   - LiveDirector là Gatekeeper duy nhất. Trọng tài quyết định: Cho phép chạy ngay (`EXECUTE_NOW`), xếp hàng (`QUEUED`), ngắt hành động hiện tại để chạy (`INTERRUPT_AND_EXECUTE`), hay từ chối (`REJECTED`).

4. **`Execution Gateway decides HOW it is executed.`**
   - Execution Gateway nhận `ActionDecision` đã được phê duyệt và điều phối tới đúng Executor cụ thể.

5. **`OBS only presents.`**
   - OBS chỉ là bộ kết xuất hình ảnh/âm thanh (Compositor/Output). Tuyệt đối không chứa business logic, state tracking, hay logic nghiệp vụ.

6. **`MC is an actuator, not the brain.`**
   - MC (Video / VNyan / AI Avatar) là performer thực thi động tác/trạng thái thị giác, không tự quyết định phản ứng hay tự quản lý luồng livestream.

7. **`No direct integration bypasses Director.`**
   - Không một module nào (kể cả TikTok Adapter, TimelineScheduler, SystemFacade, Manual Override) được phép gọi trực tiếp xuống OBS, TTS, Audio Mixer hay VNyan mà không thông qua `LiveDirector.request_action()`.

8. **`One actuator → One active owner (Action Ownership).`**
   - Tại một thời điểm, mỗi actuator (Audio Channel, MC Pose/Animation, OBS Scene/Layer) chỉ có **duy nhất MỘT action owner** nắm giữ quyền điều khiển.

9. **`Every action has Lifecycle + TTL + Preconditions + Interrupt/Resume Policy.`**
   - Mọi `ActionRequest` phải có `ttl_seconds`, danh sách `preconditions` cần thỏa mãn tại thời điểm thực thi, chính sách ngắt (`interruptible`) và chính sách khôi phục (`resumable`).

10. **`ShowState is the Single Source of Truth.`**
    - Toàn bộ thông tin về phiên live (Sản phẩm hiện tại, Scene, MC State, Audio State, Stock, Promotion, Mode) phải được đọc/ghi từ `ShowState` duy nhất với quyền sở hữu trường (Field Ownership) phân định nghiêm ngặt.

---

# 2. DEFINITION OF 4 OUTPUT LAYERS (ĐỊNH NGHĨA CHÍNH XÁC 4 TẦNG OUTPUT)

Hệ thống phân định rành mạch 4 tầng kết xuất:

```text
┌──────────────────────────────────────────────────────────────┐
│ LAYER 4 — TIKTOK PLATFORM / OVERLAY                          │
├──────────────────────────────────────────────────────────────┤
│ LAYER 3 — AI LIVE ASSISTANT / INTERACTIVE AUDIO              │
├──────────────────────────────────────────────────────────────┤
│ LAYER 2 — MC VIDEO / AVATAR / VISUAL PERFORMER               │
├──────────────────────────────────────────────────────────────┤
│ LAYER 1 — LIVE ENVIRONMENT / PRODUCT DISPLAY                 │
└──────────────────────────────────────────────────────────────┘
```

* **Layer 1 (Live Environment / Product Display):**
  - *Bản chất:* Nền tảng không gian phòng live, LED wall ảo, banner động, khung hiển thị thông tin sản phẩm (Tên, Giá, Giá khuyến mãi, Tồn kho theo thời gian thực, Đồng hồ đếm ngược, Huy hiệu ưu đãi, CTA).
  - *Quyền điều khiển:* Nhận dữ liệu kết xuất từ `ShowState` và `ProductEngine`. Độc lập với câu thoại của MC.
* **Layer 2 (MC Video / Avatar / Performer):**
  - *Bản chất:* Performer visual (Video dựng sẵn loop, AI Video, 3D Avatar, VNyan/VTubeStudio qua Spout/NDI/VirtualCam).
  - *Quyền điều khiển:* Thực thi các visual states/actions (`IDLE`, `PRESENT_PRODUCT`, `POINT_RIGHT`, `CELEBRATE`, `GREETING`) thông qua `MCExecutor`.
* **Layer 3 (AI Live Assistant / Interactive Audio):**
  - *Bản chất:* Kênh âm thanh tương tác thời gian thực (TTS Q&A, Voice Assistant, SFX, Audio alerts).
  - *Quy tắc:* **AI Assistant KHÔNG cần khớp từng cử động môi (lip-sync) với MC Video Layer 2**. Điều này giải phóng hệ thống khỏi độ trễ AI/TTS, cho phép MC vẫn chuyển động tự nhiên trong khi âm thanh giải đáp vẫn phát tức thì.
* **Layer 4 (TikTok Platform / Interaction Layer):**
  - *Phân biệt 2 chế độ:*
    - *Physical OBS Source:* Overlay các tương tác nền tảng được capture hoặc vẽ trực tiếp lên OBS (ví dụ: khung chat nổi, thông báo gift nổ trên stream).
    - *External Platform UI:* Giao diện bản địa của ứng dụng TikTok (Giỏ hàng TikTok Shop, nút Mua, Comment box mobile do app TikTok client tự vẽ đè lên RTMP stream bên ngoài OBS). Hệ thống không phụ thuộc vào việc capture TikTok Studio UI.

---

# 3. SHOWSTATE FIELD OWNERSHIP (QUYỀN SỞ HỮU TRƯỜNG DỮ LIỆU)

Để bảo đảm nguyên tắc Single Source of Truth mà không xảy ra xung đột đa luồng ghi (Race Conditions), các trường dữ liệu trong `ShowState` được phân quyền sở hữu độc quyền (Exclusive Writer):

| Nhóm trường trong `ShowState` | Trường dữ liệu cụ thể | Module sở hữu quyền Ghi (Exclusive Writer) | Quyền Đọc |
| :--- | :--- | :--- | :--- |
| **Product Slice** | `current_product_id`, `product_name`, `price`, `stock`, `promotion_id`, `discount_percent` | `ProductEngine` | Tất cả modules (Read-only) |
| **Show Slice** | `show_id`, `scene_name`, `show_mode`, `live_status`, `started_at` | `ShowEngine` / Operator Override | Tất cả modules (Read-only) |
| **MC Performer Slice** | `mc_state`, `current_mc_action_id`, `mc_mode` | `MCExecutor` | Tất cả modules (Read-only) |
| **Audio Performer Slice** | `assistant_state`, `current_audio_action_id`, `ducking_state` | `AudioExecutor` | Tất cả modules (Read-only) |
| **Arbitration Slice** | `active_action_owners`, `current_priority_level` | `LiveDirector` | Tất cả modules (Read-only) |

*Mọi module chỉ được đọc snapshot bất biến của `ShowState`. Việc cập nhật phải thông qua method/event có thẩm quyền của module sở hữu.*

---

# 4. PHÂN ĐỊNH RÕ RÀNG: EVENT vs COMMAND vs ACTION

Hệ thống nghiêm cấm việc đánh đồng 3 khái niệm này:

```text
┌────────────────────────┐       ┌────────────────────────┐       ┌────────────────────────┐
│         EVENT          │  ──►  │        COMMAND         │  ──►  │         ACTION         │
│ (Sự kiện đã xảy ra)    │       │ (Chỉ thị nghiệp vụ)    │       │ (Lệnh thực thi actuator)│
└────────────────────────┘       └────────────────────────┘       └────────────────────────┘
```

1. **Event (Past Fact - Sự kiện quá khứ):**
   - Đại diện cho điều **đã xảy ra**, có tính bất biến (`CommentReceivedEvent`, `OrderPlacedEvent`, `AudioPlaybackFinishedEvent`).
   - Đặt tên theo thì quá khứ. Phát trên `EventBus`.
2. **Command (Imperative Directive - Chỉ thị điều hành):**
   - Đại diện cho yêu cầu **cần làm** gửi đến một Engine nghiệp vụ (`ChangeProductCommand`, `EvaluateCommentCommand`, `EmergencyStopCommand`).
   - Đặt tên theo thể mệnh lệnh. Có thể bị từ chối bởi Business/Policy Rules.
3. **Action (Standardized Actuator Execution Unit):**
   - Đơn vị hành động chuẩn hóa (`ActionRequest`) xin cấp quyền điều khiển Actuator gửi tới `LiveDirector`.
   - Chứa đầy đủ: `action_id`, `actuator_domain` (AUDIO / MC / OBS / SCENE), `priority`, `ttl_seconds`, `preconditions`, `interrupt_policy`, `resume_policy`.

---

# 5. DECOUPLING: LOẠI BỎ COUPLING GIỮA DIRECTOR VÀ SYSTEMFACADE

* **`LiveDirector` là một Pure Gatekeeper:** Director KHÔNG giữ tham chiếu tới `SystemFacade`, KHÔNG giữ callback của `SystemFacade`, và KHÔNG tự gọi xuống các Executor.
* **Quy trình giao tiếp hướng một chiều chuẩn:**
  1. Module phát sinh hành động gửi: `decision = director.request_action(action_request)`
  2. `LiveDirector` trả về `ActionDecision` ngay lập tức (Sync hoặc Non-blocking Coroutine).
  3. Nếu `decision.verdict == EXECUTE_NOW` hoặc `INTERRUPT_AND_EXECUTE`: Bên gọi/Execution Gateway tiến hành điều phối Executor.
  4. Khi Executor chạy xong, gọi: `resumed_action = director.notify_action_complete(action_id, actuator_domain)`.
  5. Director cập nhật trạng thái Actuator rảnh và trả về Action cần khôi phục tiếp theo (nếu có trong `_pending_resume_queue`).

---

# 6. ACTION LIFECYCLE STATE MACHINE (VÒNG ĐỜI HÀNH ĐỘNG ĐẦY ĐỦ)

Mọi `ActionRequest` đều phải chuyển trạng thái theo đúng State Machine chuẩn:

```text
                  ┌───────────────┐
                  │    CREATED    │
                  └───────┬───────┘
                          │ submit to Director
                          ▼
                  ┌───────────────┐
            ┌────►│   REQUESTED   ├──────────────────────────────┐
            │     └───────┬───────┘                              │
            │             │ evaluate (TTL, Precondition, Prio)   │
            │             ▼                                      ▼
            │     ┌───────────────┐                      ┌───────────────┐
            │     │    QUEUED     ├────► [ EXPIRED ]     │   REJECTED    │
            │     └───────┬───────┘      [ CANCELLED ]   └───────────────┘
            │             │ admit / turn arrives
            │             ▼
            │     ┌───────────────┐
            │     │   EXECUTING   ├────► [ CANCELLED ]
            │     └───────┬───────┘      [ FAILED ]
            │             │
            │      interrupt by higher priority
            │             ▼
            │     ┌───────────────┐
            └─────┤  INTERRUPTED  ├────► [ EXPIRED ]
                  │(Resume Queue) │      [ CANCELLED ]
                  └───────────────┘
                          │
                   all executions done
                          ▼
                  ┌───────────────┐
                  │   COMPLETED   │
                  └───────────────┘
```

* **Trạng thái kết thúc hợp lệ:** `COMPLETED`, `REJECTED`, `EXPIRED`, `CANCELLED`, `FAILED`.

---

# 7. RÀNG BUỘC CHẶT CHẼ `priority_bypass`

Cờ `priority_bypass = True` là cơ chế đặc quyền và bị giới hạn nghiêm ngặt:

* **CHỈ ĐƯỢC PHÉP DÙNG TRONG 2 TRƯỜNG HỢP:**
  1. `EMERGENCY_STOP`: Lệnh dừng khẩn cấp toàn bộ hệ thống phát thanh/diễn hoạt.
  2. `OPERATOR_MANUAL_OVERRIDE`: Lệnh can thiệp trực tiếp của con người từ Control Panel.
* **NGHIÊM CẤM SỬ DỤNG CHO:**
  - `TimelineScheduler` (phải tuân thủ Priority 4).
  - `AI Live Assistant` (phải tuân thủ Priority 3).
  - `TikTokAdapter` / Social Event Handlers (phải tuân thủ Priority 5, 6).
* **Quy tắc an toàn:** Dù có cờ `priority_bypass`, lệnh vẫn **bắt buộc phải đi qua `LiveDirector.request_action(action, priority_bypass=True)`** để ghi Audit Log, thu hồi quyền Actuator hiện tại một cách an toàn, và cập nhật `ShowState` (Tuyệt đối không được bypass Director để gọi thẳng xuống phần cứng/driver).

---

# 8. IDEMPOTENCY SEMANTICS (TÍNH BÌNH ĐẲNG / CHỐNG TRÙNG LẶP)

1. **Event Idempotency:**
   - Mọi Event từ TikTok / System đều mang `event_id` duy nhất (UUID hoặc Hash(type, user_id, timestamp, text)).
   - `EventIngestion` duy trì bộ nhớ đệm (Deduplication Cache, rolling window 60s). Event trùng lặp bị drop ngay tại biên.
2. **Action Submission Idempotency:**
   - Nếu một `ActionRequest` có cùng `action_id` được gửi nhiều lần tới `LiveDirector`, Director trả về `ActionDecision` hiện tại mà không cấp phát thêm actuator hoặc làm sai lệch hàng đợi.
3. **Completion Idempotency:**
   - Gọi `notify_action_complete(action_id, actuator)` nhiều lần cho cùng một `action_id` sẽ không gây tác dụng phụ (no-op sau lần gọi đầu tiên, không double-resume).

---

# 9. GOLDEN SCENARIOS MATRIX (GS-01 → GS-17)

Toàn bộ 17 kịch bản vàng bắt buộc phải được kiểm thử tự động đạt 100% Pass trong môi trường Simulation trước khi nối thiết bị thật:

| Mã | Tên Kịch Bản | Hành vi và Kết quả mong đợi |
| :--- | :--- | :--- |
| `GS-01` | **Order Interrupts TTS** | TTS tương tác (P3) đang nói bị ngắt bởi Đơn hàng (P1). Sau khi SFX đơn hàng kết thúc, TTS tự động resume và hoàn tất. |
| `GS-02` | **Gift Interrupts Timeline** | Kịch bản nền Timeline (P4) tạm dừng khi có Gift lớn (P2) kích hoạt MC Celebrate. Sau celebration, Timeline tiếp tục. |
| `GS-03` | **Spam Throttle & Coalescing** | 50 lượt Like hoặc Comment trùng intent trong 2s chỉ kích hoạt 1 phản ứng, các sự kiện quá ngưỡng bị drop/coalesce an toàn. |
| `GS-04` | **Stale Action with Precondition** | Q&A hỏi giá sản phẩm A được lên lịch, nhưng trước khi chạy sản phẩm đổi sang B ➔ Precondition check fail ➔ Action chuyển sang `CANCELLED`, không đọc sai giá. |
| `GS-05` | **MC Actuator Single Ownership** | MC đang thực hiện `PRESENT_PRODUCT`, lệnh `DANCE` và `POINT` đến cùng lúc ➔ Director phân xử, không bao giờ gửi lệnh song song xuống VNyan. |
| `GS-06` | **Action TTL Expiration in Queue** | Reaction Like (P6, TTL=1.5s) nằm trong hàng đợi quá 1.5s ➔ Director tự chuyển trạng thái sang `EXPIRED` và drop, không phát reaction muộn. |
| `GS-07` | **TikTok Disconnect Fallback** | Mất kết nối TikTok ➔ Chuyển sang `AUTONOMOUS_TIMELINE_MODE`, không crash, tiếp tục phát kịch bản và hiển thị L1. |
| `GS-08` | **OBS Disconnect Recovery** | Mất kết nối OBS ➔ Trạng thái chuyển `DEGRADED`, hệ thống thử kết nối lại tự động, Event Bus tiếp tục đệm an toàn. |
| `GS-09` | **TTS Failure Circuit Breaker** | TTS Provider lỗi/timeout ➔ Kích hoạt Fallback Canned Response hoặc bỏ qua an toàn, không block Director. |
| `GS-10` | **Emergency Stop** | Lệnh khẩn cấp ngắt lập tức toàn bộ Audio/TTS/MC Action, giữ nguyên OBS output ở trạng thái an toàn, ghi Audit Log. |
| `GS-11` | **Action Expiration in Resume Queue** | Action P3 bị ngắt bởi P1 kéo dài 20s (vượt quá TTL 15s của P3). Khi P1 xong, Director nhận diện P3 đã `EXPIRED`, bỏ qua và resume action kế tiếp hợp lệ. |
| `GS-12` | **Precondition Invalidation on Resume** | Action P3 (hỏi tồn kho Áo Polo A) bị ngắt bởi P1. Trong lúc P1 chạy, kịch bản chuyển sang Quần Jean B. Khi P1 xong, P3 fail Precondition (`current_product_id == A`), chuyển `CANCELLED`, hủy an toàn. |
| `GS-13` | **Idempotent Completion Notification** | Executor gọi `notify_action_complete(act_01)` 2 lần do mạng/retry. Director xử lý lần 1 (resume queued action), lần 2 nhận diện no-op, không double-resume. |
| `GS-14` | **Multi-Actuator Independence** | MC Actuator đang chạy `POINT_RIGHT` (P4) trong khi Audio Actuator đang phát `TTS_Q&A` (P3). Khi Order SFX (P1) tới: Chỉ ngắt Audio Actuator, MC Actuator không bị ngắt sai actuator. |
| `GS-15` | **Operator Manual Override Audit** | Operator kích hoạt `FORCE_DISCOUNT_PUSH` với `priority_bypass=True`. Director ghi nhận Audit Log định danh Operator, thu hồi Actuator an toàn, thực thi lệnh ngay. |
| `GS-16` | **Circuit Breaker on TTS Timeout** | TTS generation bị treo quá 2.0s. `AudioExecutor` trả về `FAILED`, Director giải phóng Audio Actuator tức thì, không làm treo phiên live. |
| `GS-17` | **High-Frequency Like/Gift Storm** | 1.000 lượt Like/Gift nhỏ nổ trong 1 giây. Event Ingestion gom lại thành 1 Batch Event có kiểm soát bộ đệm, không gây tràn RAM (Bounded Buffer). |

---

# 10. VERIFICATION GATES

1. **Gate A — Domain Contracts & Models:** Pure Domain Models (Events, Actions, State, Products), 100% Pass Unit Tests, không phụ thuộc thư viện ngoài.
2. **Gate B — Director Arbitration:** `LiveDirector`, Priority Matrix, TTL, Precondition Check, Ownership, Interrupt & Resume Queue, 100% Pass Arbitration Tests.
3. **Gate C — Simulation & Replay:** `FakeExecutors`, `EventReplayEngine`, chạy thành công GS-01 đến GS-17 mà không cần TikTok/OBS thật.
4. **Gate D — Integration Adapters:** Adapter cho TikTok, OBS, TTS, VNyan thỏa mãn interface chuẩn và vượt qua Isolation Tests.
5. **Gate E — End-to-End System:** Luồng hoàn chỉnh từ TikTok Event ➔ Brain ➔ Director ➔ Gateway ➔ Presentation.
6. **Gate F — Soak Testing:** Chạy kiểm thử độ bền 24h – 72h liên tục trong môi trường Simulation, không rò rỉ bộ nhớ, không trôi trạng thái, không orphan action.
