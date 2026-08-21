# ĐẶC TẢ HỆ THỐNG

## AI AUTO LIVE COMMERCE PLATFORM

### Nền tảng tự động vận hành livestream bán hàng với MC ảo, AI Live Assistant, OBS và TikTok

**Phiên bản:** 4.1.0  
**Cập nhật lần cuối:** 2026-08-16  
**Trạng thái:** System Architecture Specification (Production Baseline)  
**Mục tiêu:** Làm tài liệu chuẩn để thiết kế, phát triển, review và nghiệm thu toàn bộ phần mềm Auto Live.  
**Nguyên tắc:** Không viết lại hệ thống hiện hữu một cách tùy tiện; ưu tiên tái sử dụng và kết nối các thành phần đã có; Cải tiến không cải lùi.

---

# 1. TẦM NHÌN SẢN PHẨM

Phần mềm không được định nghĩa là một chương trình "phát video tự động".

Nó phải được định nghĩa là:

> **Một nền tảng điều phối livestream bán hàng tự động, trong đó AI hiểu trạng thái phiên live, nhận sự kiện từ TikTok, quyết định phản ứng, điều phối MC ảo, âm thanh, nội dung sản phẩm và OBS để tạo thành một phiên livestream có khả năng vận hành liên tục với mức can thiệp của con người tối thiểu.**

Hệ thống phải phân biệt rõ 5 khái niệm:

1. **TikTok** là nền tảng và nguồn sự kiện.
2. **Live Brain** là bộ não hiểu và quyết định.
3. **LiveDirector** là trọng tài hành động.
4. **MC/AI Assistant/Environment** là các thành phần thực thi nội dung.
5. **OBS** là compositor/output engine.

Không được để OBS trở thành bộ não của hệ thống.

---

# 2. MỤC TIÊU HỆ THỐNG

## 2.1. Mục tiêu chính

Phần mềm phải có khả năng:

* Khởi tạo một phiên livestream.
* Quản lý kịch bản bán hàng.
* Quản lý sản phẩm.
* Phát nội dung nền liên tục.
* Điều khiển video MC.
* Điều khiển MC ảo/animation khi có integration.
* Phát TTS.
* Phản hồi comment.
* Phản hồi follow/share/gift.
* Xử lý câu hỏi sản phẩm.
* Điều phối các hành động đồng thời.
* Ưu tiên sự kiện quan trọng.
* Ngắt hành động có độ ưu tiên thấp khi cần.
* Khôi phục hành động bị ngắt.
* Điều khiển OBS.
* Cập nhật UI sản phẩm.
* Thay đổi scene/LED/background.
* Theo dõi trạng thái toàn bộ phiên live.
* Có cơ chế chống spam.
* Có cơ chế safety/policy.
* Có khả năng hoạt động lâu dài mà không tạo ra audio/action chồng chéo.

## 2.2. Mục tiêu dài hạn

Hệ thống phải có kiến trúc cho phép thay đổi:

* Video MC.
* AI Avatar.
* VNyan.
* VTube Studio.
* Avatar realtime.
* TTS provider.
* LLM provider.
* OBS.
* TikTok event adapter.

mà không phải viết lại Live Brain.

---

# 3. NGUYÊN TẮC KIẾN TRÚC CỐT LÕI

## 3.1. Single Source of Truth

Không được tồn tại nhiều nguồn sự thật độc lập cho cùng một trạng thái.

Ví dụ:

```text
current_product
current_scene
mc_state
assistant_state
promotion
stock
show_mode
```

phải được quản lý từ một Show State thống nhất.

Không được để:

```text
MC Engine có product riêng
AI có product riêng
OBS có product riêng
UI có product riêng
```

rồi tự đồng bộ bằng các biến rời rạc.

---

# 4. KIẾN TRÚC TỔNG THỂ

```text
                         ┌───────────────────────┐
                         │       TIKTOK         │
                         │ Comment / Gift /      │
                         │ Follow / Share / etc. │
                         └───────────┬───────────┘
                                     │
                                     ▼
                         ┌───────────────────────┐
                         │   EVENT INGESTION     │
                         │ Normalize / Validate  │
                         │ Deduplicate           │
                         └───────────┬───────────┘
                                     │
                                     ▼
                         ┌───────────────────────┐
                         │       EVENT BUS       │
                         └───────────┬───────────┘
                                     │
                                     ▼
                 ┌────────────────────────────────────┐
                 │            LIVE BRAIN              │
                 │                                    │
                 │ Context Engine                     │
                 │ Intent Engine                      │
                 │ Priority Engine                    │
                 │ Response Planner                   │
                 │ Policy / Safety                    │
                 └──────────────────┬─────────────────┘
                                    │
                                    ▼
                 ┌────────────────────────────────────┐
                 │        ACTION ARBITRATION          │
                 │                                    │
                 │        SHOW DIRECTOR               │
                 │        LiveDirector                │
                 └──────────────────┬─────────────────┘
                                    │
                                    ▼
                 ┌────────────────────────────────────┐
                 │       EXECUTION GATEWAY            │
                 └───────┬────────────┬───────────────┘
                         │            │
             ┌───────────┘            └──────────────┐
             ▼                                        ▼
      ┌──────────────┐                        ┌──────────────┐
      │ MC ENGINE    │                        │ AUDIO ENGINE │
      └──────┬───────┘                        └──────┬───────┘
             │                                       │
             └────────────────┬──────────────────────┘
                              ▼
                    ┌──────────────────┐
                    │   OBS COMPOSER   │
                    └────────┬─────────┘
                             │
                             ▼
                       TIKTOK LIVE
```

---

# 5. BỐN LỚP OUTPUT CHO OBS

Đây là yêu cầu nền tảng của sản phẩm.

Phần mềm phải tạo và quản lý **4 lớp nội dung độc lập**.

## LAYER 1 — LIVE ENVIRONMENT

Lớp dưới cùng.

Chịu trách nhiệm tạo không gian livestream.

Bao gồm:

* Studio.
* Background.
* LED wall.
* Đèn.
* Module trang trí.
* Logo.
* Product display.
* Product information.
* Promotion.
* Countdown.
* Badge.
* Stock.
* Giá.
* CTA.
* Animation môi trường.

Ví dụ:

```text
┌─────────────────────────────────────────────┐
│                  LED WALL                   │
│                                             │
│          SẢN PHẨM ĐANG GIỚI THIỆU           │
│                                             │
│  Áo Polo Nam                                │
│  299.000đ     -35%                          │
│  Còn 17 sản phẩm                            │
└─────────────────────────────────────────────┘
```

Layer 1 không phụ thuộc trực tiếp vào câu thoại của MC.

Nó nhận dữ liệu từ `ShowState` và `ProductEngine`.

---

# 6. LAYER 2 — MC VIDEO / MC AVATAR

Layer 2 là visual performer.

Có thể là:

* Video MC dựng sẵn.
* Video loop.
* AI-generated video.
* AI Avatar.
* VNyan.
* VTube Studio.
* Nhân vật 3D.
* Animation.
* Gesture.

MC không phải là bộ não của hệ thống.

MC là một **actuator/visual performer**.

Ví dụ:

```text
MC_STATE = PRESENT_PRODUCT

MC_ACTION = POINT_RIGHT

MC_ACTION = GREETING

MC_ACTION = CELEBRATE

MC_ACTION = IDLE
```

Hệ thống phải có khả năng thay MC implementation mà không ảnh hưởng Live Brain.

---

# 7. LAYER 3 — AI LIVE ASSISTANT

Layer 3 là hệ thống âm thanh tương tác.

Đây là một thành phần độc lập với MC.

Nguyên tắc bắt buộc:

> **AI Assistant không cần khớp từng câu thoại với MC Video.**

Ví dụ:

MC đang trong video giới thiệu sản phẩm.

Khách hỏi:

> "Có size L không?"

AI Assistant có thể lập tức phát:

> "Dạ size L hiện vẫn còn hàng anh chị nhé."

MC không cần thực hiện animation nói câu đó.

Đây là mô hình:

```text
TikTok Event
     ↓
AI Live Assistant
     ↓
TTS
     ↓
Audio Output
```

Không được thiết kế thành:

```text
MC nói
  ↓
AI cố bắt chước MC
```

---

# 8. LAYER 4 — TIKTOK PLATFORM

Layer 4 đại diện cho nội dung/interaction của nền tảng TikTok.

Có thể bao gồm:

* Comment.
* Viewer information.
* Follow.
* Gift.
* Like.
* Share.
* Notification.
* Product interaction.
* TikTok Studio information.

Cần phân biệt:

**Nếu Layer 4 là nội dung được capture vào OBS**, nó là một OBS source.

Nếu TikTok tự render UI bên ngoài output OBS, thì nó không phải một OBS layer vật lý mà là platform layer.

Implementation phải giữ abstraction này để tránh phụ thuộc sai vào TikTok Studio.

---

# 9. SHOW STATE

`ShowState` là trạng thái trung tâm của phiên live.

Ví dụ:

```python
ShowState(
    show_id,
    scene,
    current_product,
    current_promotion,
    mc_state,
    assistant_state,
    show_mode,
    live_status
)
```

Dữ liệu có thể bao gồm:

```json
{
  "show_id": "LIVE001",
  "scene": "PRODUCT_PRESENTATION",
  "product": {
    "id": "SKU001",
    "name": "Áo Polo Nam",
    "price": 299000,
    "stock": 17,
    "discount": 35
  },
  "mc": {
    "state": "PRESENT_PRODUCT",
    "action": null
  },
  "assistant": {
    "state": "IDLE"
  },
  "show_mode": "AUTO",
  "live_status": "RUNNING"
}
```

Mọi engine đọc trạng thái này.

Không tự duy trì một state độc lập trái ngược với ShowState.

---

# 10. PRODUCT ENGINE

Product Engine quản lý:

* SKU.
* Tên.
* Giá.
* Giá khuyến mãi.
* Tồn kho.
* Variant.
* Size.
* Màu.
* CTA.
* Promotion.
* Product image.
* Product video.
* Product script.

Product Engine cung cấp context cho:

```text
Layer 1
AI Assistant
MC Engine
Show Engine
Promotion Engine
```

Ví dụ:

```text
SKU001
 ├── name
 ├── price
 ├── stock
 ├── sizes
 ├── colors
 ├── promotion
 ├── selling_points
 └── FAQ
```

AI không được tự bịa stock/price.

---

# 11. EVENT INGESTION

Tất cả event từ TikTok phải đi qua một lớp adapter.

Không cho từng module đọc TikTok trực tiếp.

```text
TikTok
   ↓
TikTok Adapter
   ↓
Normalized Event
```

Ví dụ:

```json
{
  "event_id": "evt_123",
  "type": "COMMENT",
  "user_id": "u001",
  "text": "Có size L không?",
  "timestamp": 123456
}
```

Các event tối thiểu:

```text
COMMENT
FOLLOW
LIKE
SHARE
GIFT
ORDER
VIEWER_COUNT
PRODUCT_INTERACTION
SYSTEM_EVENT
```

---

# 12. EVENT BUS

Event Bus là xương sống tương tác.

Không được:

```text
TikTokListener
    ↓
SystemFacade
    ↓
TTS
```

Mà phải:

```text
TikTokListener
    ↓
Event Bus
    ↓
Live Brain
```

Một event có thể được nhiều engine quan tâm.

Ví dụ Gift:

```text
Gift
 ├── AI Assistant
 ├── MC Engine
 ├── Product/Promotion Engine
 ├── Analytics
 └── Director
```

---

# 13. LIVE BRAIN

Live Brain trả lời 4 câu hỏi:

### 13.1. Điều gì vừa xảy ra?

Event understanding.

### 13.2. Nó có quan trọng không?

Priority/Intent.

### 13.3. Hệ thống nên phản ứng thế nào?

Response Planning.

### 13.4. Hành động đó có được phép thực thi ngay không?

LiveDirector.

Pipeline:

```text
EVENT
 ↓
UNDERSTAND
 ↓
INTENT
 ↓
CONTEXT
 ↓
PLAN
 ↓
ACTION REQUEST
 ↓
DIRECTOR
 ↓
EXECUTE
```

---

# 14. CONTEXT ENGINE

Context Engine cung cấp:

* Sản phẩm hiện tại.
* Kịch bản hiện tại.
* MC state.
* Audio state.
* Promotion.
* Stock.
* Các event gần nhất.
* Người dùng/comment gần nhất.
* Hành động đang chạy.

Ví dụ AI nhận:

```text
Comment: "Size L còn không?"
```

Context:

```text
current_product = SKU001
size_L_stock = 12
promotion = 35%
```

AI mới tạo câu trả lời.

---

# 15. INTENT ENGINE

Không phải comment nào cũng cần TTS.

Ví dụ:

```text
"Đẹp quá"
```

→ SOCIAL_RESPONSE

```text
"Còn size L không?"
```

→ PRODUCT_QUERY

```text
"Giá bao nhiêu?"
```

→ PRICE_QUERY

```text
"Cho tôi link"
```

→ PURCHASE_INTENT

```text
"😂😂"
```

→ LOW_VALUE_SOCIAL

Intent Engine giúp tránh việc LLM phản ứng vô nghĩa với mọi comment.

---

# 16. PRIORITY ENGINE

Hệ thống phải ưu tiên hành động.

Đặc tả hiện tại đã chốt thứ tự:

| Priority | Action           | Xử lý                            |
| -------: | ---------------- | -------------------------------- |
|        1 | CRITICAL / Order | Ngắt hành động thấp hơn          |
|        2 | MAJOR_GIFT       | Ngắt priority thấp hơn           |
|        3 | TTS_INTERACTIVE  | Queue nếu priority 1–2 đang chạy |
|        4 | TTS_TIMELINE     | Pause khi priority 1–3 xuất hiện |
|        5 | SOCIAL           | Chống spam                       |
|        6 | LIKE             | Có thể bỏ qua                    |
|       10 | BGM              | Duck volume                      |

Số càng nhỏ thì ưu tiên càng cao. Quy tắc này đã được chốt trong đặc tả hiện tại và không được tự ý đảo khi triển khai.

---

# 17. SHOW DIRECTOR

`LiveDirector` là **gatekeeper**.

Nguyên tắc tuyệt đối:

```text
Không module nào được trực tiếp:
    obs_controller.*
    tts_engine.generate_speech()
    audio_mixer.on_speaking_start/end()

trước khi xin phép Director.
```

Đặc tả hiện tại xác định đây là nguyên tắc không thương lượng.

---

# 18. ACTION REQUEST

Mọi action phải được chuẩn hóa.

```python
@dataclass
class ActionRequest:
    action_id: str
    action_type: str
    priority: AudioPriority
    payload: Dict[str, Any]
    requested_at: float
```

Các action hiện tại gồm:

```text
SFX_ORDER
TTS_INTERACTIVE
TTS_TIMELINE
GIFT_EFFECT
SOCIAL_CHIME
LIKE_POP
```

Đây là abstraction hiện tại của Phase 1.

Về Phase 2, abstraction này cần mở rộng để bao phủ:

```text
AUDIO
MC
OBS
SCENE
UI
```

nhưng không nên trộn thay đổi kiến trúc đó vào Phase 1.

---

# 19. ACTION DECISION

Director trả:

```python
@dataclass
class ActionDecision:
    action_id: str
    verdict: str
    interrupted_action_id: Optional[str]
    reason: str
```

Các verdict:

```text
EXECUTE_NOW
QUEUED
INTERRUPT_AND_EXECUTE
REJECTED
```

Director không tự gọi TTS hoặc OBS.

Đặc tả hiện tại yêu cầu rõ `request_action()` chỉ quyết định, bên thực thi mới thực hiện.

---

# 20. ACTION ARBITRATION

Ví dụ:

```text
TTS_INTERACTIVE
priority 3
đang chạy
```

Có event:

```text
ORDER
priority 1
```

Director:

```text
TTS priority 3
      ↓
ORDER priority 1
      ↓
INTERRUPT_AND_EXECUTE
      ↓
TTS → pending_resume_queue
      ↓
ORDER SFX
      ↓
complete
      ↓
TTS resume
```

TTS không bị mất.

Không được tạo lại một TTS mới từ đầu nếu action cũ có thể resume.

---

# 21. RESUME QUEUE

`_pending_resume_queue` là hàng đợi **khôi phục**, không phải hàng đợi event mới.

Đây là hai khái niệm phải tách biệt:

```text
AsyncTaskQueue
    = nhận / xử lý công việc mới

_pending_resume_queue
    = khôi phục hành động đã bị interrupt
```

Không được gộp hai hàng đợi. Đặc tả hiện tại đã quy định rõ điểm này.

Resume queue không được thuần FIFO.

Ví dụ:

```text
TTS_TIMELINE priority 4
TTS_INTERACTIVE priority 3
```

thì priority 3 phải được khôi phục trước.

---

# 22. ACTION LIFECYCLE

Mỗi action phải có lifecycle:

```text
REQUESTED
    ↓
DECIDED
    ↓
QUEUED / EXECUTING
    ↓
INTERRUPTED
    ↓
RESUMABLE
    ↓
RESUMED
    ↓
COMPLETED
```

Hoặc:

```text
REQUESTED
    ↓
REJECTED
```

Không được để action tồn tại mà hệ thống không biết nó đang ở trạng thái nào.

---

# 23. ACTION COMPLETION

Bên thực thi gọi:

```python
notify_action_complete(action_id)
```

Director trả action tiếp theo cần resume.

Đặc tả hiện tại yêu cầu cơ chế này để đóng vòng:

```text
interrupt
→ execute priority cao
→ complete
→ resume action cũ
```

thay vì chỉ chuyển audio scene về NORMAL.

---

# 24. EXECUTION GATEWAY

Đây là kiến trúc nên được đưa vào Phase 2.

```text
LiveDirector
      ↓
ActionDecision
      ↓
ExecutionGateway
      ├── AudioExecutor
      ├── MCExecutor
      ├── OBSExecutor
      ├── SceneExecutor
      └── UIExecutor
```

Director quyết định:

> "Được phép chạy."

Executor quyết định:

> "Chạy bằng implementation nào."

Director không biết:

```text
VNyan API
OBS API
TTS Provider
Audio Device
```

---

# 25. MC ENGINE

MC Engine phải là một State Machine.

Các state ví dụ:

```text
IDLE
GREETING
PRESENT_PRODUCT
LISTENING
REACTING
CELEBRATING
CTA
CLOSING
```

MC action:

```text
GREETING
POINT_LEFT
POINT_RIGHT
POINT_DOWN
PRESENT
CELEBRATE
DANCE
APOLOGY
THANK
IDLE
```

Mỗi action cần metadata:

```text
priority
duration
interruptible
resume_policy
exclusive_group
```

---

# 26. MC ACTION ARBITRATION

Không cho phép:

```text
DANCE
+
POINT
+
CELEBRATE
```

chạy đồng thời nếu chúng cùng điều khiển cùng một actuator.

Ví dụ:

```text
MC đang PRESENT_PRODUCT
          ↓
Gift lớn
          ↓
CELEBRATE
```

Director phải biết:

```text
PRESENT_PRODUCT
    interruptible = true

CELEBRATE
    priority = high
```

Sau celebration:

```text
CELEBRATE complete
      ↓
resume PRESENT_PRODUCT
```

---

# 27. VNyan / AVATAR INTEGRATION

VNyan hoặc avatar engine không phải Live Brain.

Nó là:

```text
MC Executor
```

Pipeline:

```text
Live Brain
    ↓
Action
    ↓
Director
    ↓
MC Executor
    ↓
VNyan
    ↓
Animation
    ↓
Avatar
```

Không được:

```text
TikTok event
    ↓
VNyan trực tiếp
```

vì sẽ tạo ra nhiều nguồn điều khiển MC.

---

# 28. AUDIO ENGINE

Audio Engine quản lý:

* TTS.
* SFX.
* BGM.
* Volume.
* Ducking.
* Audio tracks.
* Playback state.

`AudioMixer.on_speaking_start/end` và logic ducking hiện tại được giữ nguyên theo đặc tả, không viết lại trong Phase 1.

---

# 29. AUDIO DUCKING

Ví dụ:

```text
BGM = 100%
        ↓
TTS starts
        ↓
BGM = 20%
        ↓
TTS complete
        ↓
BGM = 100%
```

Không được coi ducking là priority arbitration.

Hai cơ chế khác nhau:

```text
Priority
= quyết định action nào được chạy.

Ducking
= điều chỉnh volume khi nhiều audio track cùng tồn tại.
```

---

# 30. TIMELINE ENGINE

TimelineScheduler chịu trách nhiệm nội dung nền.

Ví dụ:

```text
00:00 Greeting
00:20 Product intro
01:00 Product benefits
02:00 CTA
03:00 Social engagement
04:00 Product reminder
```

Timeline không được tự gọi TTS/OBS.

Nó phải:

```text
Timeline
   ↓
ActionRequest
   ↓
Director
```

Khi bị Q&A priority 3:

```text
Timeline priority 4
       ↓
pause
       ↓
Q&A
       ↓
complete
       ↓
resume
```

Đây là hành vi đã được yêu cầu trong đặc tả hiện tại.

---

# 31. AI ASSISTANT STATE MACHINE

AI Assistant:

```text
IDLE
 ↓
LISTENING
 ↓
UNDERSTANDING
 ↓
DECIDING
 ↓
GENERATING
 ↓
SAFETY_CHECK
 ↓
TTS
 ↓
SPEAKING
 ↓
COOLDOWN
```

Không được tạo hàng loạt TTS khi comment dồn dập.

---

# 32. COMMENT COALESCING

Ví dụ 20 người hỏi:

```text
"Giá bao nhiêu?"
"Giá?"
"Bao nhiêu vậy?"
"ib giá"
```

Không nên phát 4 câu TTS.

Context Engine có thể gom:

```text
Intent = PRICE_QUERY
count = 4
```

AI trả lời một lần.

---

# 33. SPAM CONTROL

Các event có tần suất cao phải có throttle.

Ví dụ:

```text
LIKE
SOCIAL_CHIME
FOLLOW
```

Đặc tả hiện tại đã quy định social chime phải chống spam và like có thể bỏ qua.

---

# 34. SAFETY / POLICY ENGINE

AI response phải qua:

```text
Generated Response
      ↓
Policy Check
      ↓
Allowed?
  /       \
YES       NO
 ↓         ↓
TTS      Rewrite / Reject
```

Kiểm tra tối thiểu:

* Không bịa giá.
* Không bịa tồn kho.
* Không bịa chương trình.
* Không đưa claim sản phẩm không có trong dữ liệu.
* Không tạo phản hồi không phù hợp.
* Không spam.
* Không nói mâu thuẫn với ShowState.

---

# 35. SHOW ENGINE

Show Engine quản lý:

```text
SHOW_START
SHOW_RUNNING
PRODUCT_CHANGE
PROMOTION_CHANGE
SCENE_CHANGE
PAUSE
EMERGENCY_STOP
SHOW_END
```

Ví dụ đổi sản phẩm:

```text
Product A
    ↓
Product Change
    ↓
ShowState update
    ↓
Layer 1 update
    ↓
AI Context update
    ↓
MC context update
    ↓
Timeline update
```

---

# 36. OBS ENGINE

OBS chỉ thực hiện presentation.

Các nguồn:

```text
L1 Environment
L2 MC
L3 Audio
L4 Platform/UI
```

OBS không tự quyết định:

* Khi nào MC đổi.
* Khi nào AI nói.
* Khi nào sản phẩm đổi.
* Comment nào quan trọng.
* Gift nào cần phản ứng.

Các quyết định đó đến từ hệ thống phía trên.

---

# 37. MANUAL OVERRIDE

Người vận hành phải có quyền override.

Ví dụ:

```text
Force CTA
Force Order Celebration
Force MC Action
Mute AI
Pause Timeline
Change Product
Emergency Stop
```

Nhưng manual override cũng phải đi qua Director.

Đặc tả hiện tại yêu cầu `/api/director/override` không được bypass `request_action()`.

Nguyên tắc:

> Manual override thay đổi priority hoặc tạo action đặc biệt; không được phá vỡ arbitration.

---

# 38. EMERGENCY STOP

Phải có một lệnh:

```text
EMERGENCY_STOP
```

có thể:

* Dừng TTS.
* Dừng SFX.
* Dừng MC action.
* Pause timeline.
* Giữ background.
* Giữ OBS output.
* Hoặc chuyển sang fallback scene.

Emergency Stop là ngoại lệ hệ thống và phải được audit.

---

# 39. OBS / MC / AUDIO COMMAND FLOW

Mọi command phải có:

```text
command_id
action_id
timestamp
source
target
payload
```

Ví dụ:

```json
{
  "command_id": "cmd001",
  "action_id": "act001",
  "source": "LiveDirector",
  "target": "MCExecutor",
  "action": "CELEBRATE"
}
```

---

# 40. ACKNOWLEDGEMENT

Executor nên trả:

```text
ACCEPTED
STARTED
COMPLETED
FAILED
```

Ví dụ:

```text
Director
   ↓
MCExecutor
   ↓
ACCEPTED
   ↓
STARTED
   ↓
COMPLETED
```

Nếu executor thất bại:

```text
FAILED
 ↓
Director
 ↓
Fallback
```

Không được coi "đã gửi command" là "đã thực thi thành công".

---

# 41. FAILURE HANDLING

Ví dụ TTS provider lỗi:

```text
TTS
 ↓
FAIL
 ↓
Retry?
 ↓
Fallback TTS
 ↓
Fallback message
 ↓
Skip
```

Ví dụ VNyan mất kết nối:

```text
MCExecutor
 ↓
Connection Lost
 ↓
Director
 ↓
MC fallback
 ↓
Video MC / Idle
```

Livestream không được crash chỉ vì một executor chết.

---

# 42. OBS DISCONNECTED

Nếu OBS mất kết nối:

```text
OBS heartbeat
      ↓
FAILED
      ↓
System status = DEGRADED
      ↓
Retry connection
```

Các event TikTok vẫn có thể được lưu/queue tùy loại.

---

# 43. TIKTOK EVENT DISCONNECTED

Nếu TikTok event listener mất kết nối:

```text
EVENT SOURCE = OFFLINE
```

Hệ thống chuyển sang:

```text
AUTONOMOUS TIMELINE MODE
```

Trong mode này:

* Timeline tiếp tục.
* MC tiếp tục.
* Product UI tiếp tục.
* AI interaction realtime tạm dừng.
* Không được giả vờ rằng hệ thống vẫn nhận comment.

---

# 44. SHOW MODES

Tối thiểu:

```text
MANUAL
SEMI_AUTO
AUTO
EMERGENCY
```

### MANUAL

Người vận hành quyết định.

### SEMI_AUTO

AI đề xuất, người duyệt.

### AUTO

AI tự quyết định trong policy.

### EMERGENCY

Chỉ giữ các chức năng tối thiểu.

---

# 45. OBS SCENE MODEL

OBS scene nên có cấu trúc:

```text
LIVE_MAIN
 ├── L1_ENVIRONMENT
 ├── L2_MC
 ├── L3_AUDIO
 └── L4_PLATFORM
```

Không tạo quá nhiều scene chỉ để thay đổi một state nhỏ.

Ưu tiên:

```text
Scene
+
Source visibility
+
Media state
+
Transform
+
Filter
```

---

# 46. DATA MODEL CỐT LÕI

Các entity chính:

```text
Show
Product
Promotion
Scene
MCProfile
MCAction
AudioAsset
Timeline
Event
Intent
ActionRequest
ActionDecision
Execution
LiveState
AuditLog
```

---

# 47. AUDIT LOG

Mọi quyết định quan trọng phải có log.

Ví dụ:

```text
14:32:01
EVENT: COMMENT

14:32:02
INTENT: PRODUCT_QUERY

14:32:02
ACTION: TTS_INTERACTIVE

14:32:02
DIRECTOR:
EXECUTE_NOW

14:32:03
TTS STARTED

14:32:07
TTS COMPLETED
```

Nếu action bị ngắt:

```text
ACTION TTS_123
INTERRUPTED BY ORDER_456
```

Điều này rất quan trọng để debug livestream.

---

# 48. OBS / MC / AUDIO DEBUGGING

Hệ thống cần một "Action Inspector".

Ví dụ UI:

```text
CURRENT ACTION
────────────────────────
TTS_INTERACTIVE
Priority: 3
State: SPEAKING
Started: 14:32:02

PENDING
────────────────────────
ORDER CELEBRATION
Priority: 1

RESUME
────────────────────────
Timeline TTS
Priority: 4
```

Điều này giúp người vận hành nhìn được **vì sao hệ thống đang làm gì**.

---

# 49. EVENT INSPECTOR

Hiển thị:

```text
14:32:01 COMMENT
14:32:02 PRODUCT_QUERY
14:32:10 GIFT
14:32:11 ORDER
```

Kèm:

```text
intent
priority
decision
executor
result
```

---

# 50. OBS CONTROL PANEL

Phải có:

```text
OBS Connected
Scene
Streaming
Recording
FPS
Dropped Frames
Audio Level
```

Không chỉ đơn giản là nút Start/Stop.

---

# 51. MC CONTROL PANEL

Phải hiển thị:

```text
MC Engine
Connected

Current State:
PRESENT_PRODUCT

Current Action:
POINT_RIGHT

Action:
STARTED

VNyan:
CONNECTED
```

Nếu MC action không thực thi:

```text
MC ACTION FAILED
Reason:
VNyan node unavailable
```

Không được chỉ hiển thị "command sent".

---

# 52. AUDIO CONTROL PANEL

Hiển thị:

```text
BGM
TTS
SFX
Current Speaker
Current Priority
Queue
Resume Queue
Duck State
```

---

# 53. TEST ARCHITECTURE

Không được chỉ test từng class.

Phải có:

```text
Unit Test
Integration Test
E2E Simulation
Soak Test
Failure Recovery Test
```

---

# 54. TEST CASE BẮT BUỘC 1

```text
TTS_INTERACTIVE priority 3
        ↓
đang SPEAKING

ORDER priority 1
        ↓

TTS INTERRUPTED

ORDER SFX
        ↓
COMPLETED

TTS RESUMED
        ↓
COMPLETED
```

Đây là test lõi đã được quy định trong đặc tả hiện tại.

---

# 55. TEST CASE BẮT BUỘC 2

Hai LIKE trong thời gian cực ngắn:

```text
LIKE
LIKE
```

Kết quả:

```text
LIKE #1 → execute
LIKE #2 → dropped
```

Không được tạo queue vô hạn.

---

# 56. TEST CASE BẮT BUỘC 3

```text
TIMELINE TTS
    ↓
INTERACTIVE Q&A
    ↓
Timeline.pause()
    ↓
Q&A
    ↓
complete
    ↓
Timeline.resume()
```

Không được yêu cầu SystemFacade tự xử lý resume bằng tay.

---

# 57. TEST CASE BẮT BUỘC 4

Manual override trong lúc TTS:

```text
TTS running
      ↓
force_order_celebration
      ↓
Director
      ↓
arbitration
      ↓
NO DOUBLE AUDIO
```

---

# 58. TEST CASE BẮT BUỘC 5 — MC

```text
MC = PRESENT_PRODUCT
       ↓
GIFT
       ↓
CELEBRATE
       ↓
CELEBRATE COMPLETE
       ↓
PRESENT_PRODUCT RESUME
```

Không được:

```text
PRESENT_PRODUCT
+
CELEBRATE
```

đồng thời nếu hai action dùng cùng actuator.

---

# 59. TEST CASE BẮT BUỘC 6 — PRODUCT

```text
Product A
 ↓
Comment hỏi giá
 ↓
Product change → B
 ↓
AI trả lời
```

AI phải dùng Product B nếu event được xử lý sau khi state chuyển sang B.

---

# 60. TEST CASE BẮT BUỘC 7 — FAILURE

```text
TTS provider DOWN
 ↓
AI response
 ↓
Fallback
 ↓
Không crash livestream
```

---

# 61. TEST CASE BẮT BUỘC 8 — LONG RUN

Chạy simulation nhiều giờ:

```text
Comment
Gift
Like
Follow
Share
Product Change
TTS
SFX
Timeline
MC
OBS
```

Mục tiêu:

* Không memory leak.
* Không queue tăng vô hạn.
* Không action bị orphan.
* Không audio chồng sai.
* Không duplicate event.
* Không state drift.

---

# 62. DEFINITION OF DONE — PHASE 1

Phase 1 chỉ hoàn thành khi:

* `ActionRequest` tồn tại.
* `ActionDecision` tồn tại.
* `LiveDirector.request_action()` hoạt động.
* `notify_action_complete()` hoạt động.
* Resume queue hoạt động.
* Priority đúng.
* `priority_bypass` được sử dụng.
* SystemFacade không bypass Director.
* Timeline không bypass Director.
* Manual override không bypass Director.
* Tất cả test tranh chấp audio pass.
* Toàn bộ test hiện tại pass.

Các yêu cầu này tương ứng với checklist nghiệm thu đã có trong đặc tả nguồn.

---

# 63. DEFINITION OF DONE — TOÀN HỆ THỐNG

Phần mềm Auto Live chỉ được coi là hoàn thành khi:

```text
TikTok Event
 ↓
Event Bus
 ↓
Live Brain
 ↓
Context
 ↓
Intent
 ↓
Priority
 ↓
Policy
 ↓
Director
 ↓
Action Arbitration
 ↓
Execution Gateway
 ↓
MC / Audio / OBS / Scene
 ↓
Live Output
```

có thể chạy ổn định mà không cần người vận hành xử lý các tranh chấp thông thường.

---

# 64. PHÂN RANH GIỚI TRÁCH NHIỆM

| Thành phần     | Trách nhiệm      | Không được làm          |
| -------------- | ---------------- | ----------------------- |
| TikTok Adapter | Nhận event       | Tự điều khiển MC        |
| Event Bus      | Phân phối event  | Quyết định action       |
| Context Engine | Cung cấp context | Tự phát TTS             |
| Intent Engine  | Hiểu event       | Điều khiển OBS          |
| Live Brain     | Lập kế hoạch     | Bypass Director         |
| LiveDirector   | Trọng tài        | Tự thực thi             |
| AudioExecutor  | Phát audio       | Tự quyết định priority  |
| MCExecutor     | Điều khiển MC    | Tự phản ứng event       |
| Show Engine    | Điều phối show   | Bypass Director         |
| Product Engine | Product state    | Tự phát TTS             |
| OBS Engine     | Presentation     | Làm business logic      |
| TikTok         | Platform         | Không phải system brain |

---

# 65. QUY TẮC CHỐNG "MULTIPLE SOURCES OF TRUTH"

Các lỗi sau bị coi là kiến trúc sai:

```text
❌ TikTokListener → TTS trực tiếp
❌ TikTokListener → VNyan trực tiếp
❌ TimelineScheduler → OBS trực tiếp
❌ SystemFacade → TTS không qua Director
❌ Manual Override → bypass Director
❌ MC Engine tự quyết định priority
❌ AI tự quyết định interrupt action
❌ OBS tự quyết định business logic
```

Mọi đường đều phải đi qua:

```text
Event
 ↓
Brain
 ↓
Director
 ↓
Executor
```

---

# 66. KIẾN TRÚC PHÁT TRIỂN THEO GIAI ĐOẠN

## Phase 1 — Director Gatekeeper

Tái sử dụng:

```text
LiveDirector
AudioMixer
AudioPriority
AudioScenePreset
TimelineScheduler
SystemFacade
```

Mục tiêu:

> Không còn audio/OBS action quan trọng nào chạy mà không qua Director.

Không viết lại từ đầu. Đây là yêu cầu rõ ràng trong đặc tả hiện tại.

---

## Phase 2 — Action Execution Architecture

Thêm:

```text
ExecutionGateway
AudioExecutor
MCExecutor
OBSExecutor
SceneExecutor
```

Mục tiêu:

> Tách quyết định khỏi thực thi.

---

## Phase 3 — Live Brain

Thêm:

```text
Event Bus
Context Engine
Intent Engine
Response Planner
Policy Engine
```

Mục tiêu:

> Hệ thống hiểu livestream thay vì chỉ chạy action.

---

## Phase 4 — Advanced MC

Tích hợp:

```text
VNyan
AI Avatar
Animation State Machine
Gesture Engine
Expression Engine
```

Mục tiêu:

> MC trở thành visual performer có khả năng phản ứng theo context.

---

## Phase 5 — Autonomous Commerce

Thêm:

```text
Product Intelligence
Promotion Engine
Conversion Signals
Customer Intent
Adaptive Script
```

Mục tiêu:

> Hệ thống tự tối ưu cách bán hàng theo diễn biến livestream.

---

# 67. MÔ HÌNH TƯ DUY CUỐI CÙNG

Toàn bộ hệ thống phải được hiểu như sau:

```text
                    TIKTOK
                       │
                 "Điều gì xảy ra?"
                       │
                       ▼
                  EVENT BUS
                       │
                       ▼
                  LIVE BRAIN
                       │
             "Nên làm gì?"
                       │
                       ▼
                 LIVE DIRECTOR
                       │
             "Có được phép?"
                       │
                       ▼
              EXECUTION GATEWAY
                       │
          ┌────────────┼────────────┐
          ▼            ▼            ▼
         MC          AUDIO         OBS
          │            │            │
          └────────────┼────────────┘
                       ▼
                   LIVESTREAM
```

Đây là kiến trúc nền tảng.

**4 lớp OBS chỉ là phần hiển thị cuối cùng:**

```text
L1 = Environment
L2 = MC
L3 = AI Assistant
L4 = TikTok Platform
```

Còn **bộ não thực sự nằm bên trên 4 lớp đó**.

---

# 68. NGUYÊN TẮC VÀNG CỦA DỰ ÁN

> **Event không được biến thành action trực tiếp.**

Phải luôn:

```text
EVENT
 ↓
UNDERSTAND
 ↓
CONTEXT
 ↓
INTENT
 ↓
PLAN
 ↓
DIRECT
 ↓
EXECUTE
 ↓
VERIFY
 ↓
COMPLETE
```

Và:

> **MC không phải bộ não. OBS không phải bộ não. TTS không phải bộ não. TikTok không phải bộ não.**

**Live Brain quyết định.**

**LiveDirector phân xử.**

**Executor thực thi.**

**OBS trình diễn.**

Đây là ranh giới kiến trúc cần được giữ nguyên trong toàn bộ quá trình phát triển.
 
---
 
# 14. PHỤ LỤC KIẾN TRÚC BỔ SUNG (VERSION 4.1.0)
 
 Phiên bản 4.1.0 mở rộng kiến trúc với 5 thành phần tự động hóa hướng tới trải nghiệm "Zero-Friction" cho người bán hàng:
 
 ## 14.1. Pre-Flight Checklist Subsystem
 - **Endpoint:** `GET /api/preflight/check`
 - **Nguyên lý:** Kiểm tra trạng thái sẵn sàng của 5 thành phần (OBS WebSocket, Pinned Product, Timeline Segments, Server State, Product Queue) theo dạng Read-Only (Non-Destructive) trước khi người dùng phát sóng.
 
 ## 14.2. Flash Sale Scheduler Subsystem
 - **Thành phần:** `FlashSaleTimerConfig` và coroutine `_run_flash_sale_loop()` trong `TimelineEngine`.
 - **Priority Level:** Priority 4 (`AudioPriority.TTS_TIMELINE`) gửi qua `LiveDirector` — đảm bảo không làm gián đoạn câu trả lời Q&A (Priority 3) hay âm thanh chúc mừng đơn (Priority 1).
 
 ## 14.3. Anti-Repeat Script Scrambler
 - **Thành phần:** `GeneratedSegment.script_variants` (3 biến thể per segment) và `TimelineEngine._pick_script()`.
 - **Mục tiêu:** Ngăn chặn thuật toán TikTok AI nhận diện phòng live phát lại nội dung video lặp (duplicate detection).
 
 ## 14.4. Closed-Loop OBS Scene Auto-Switch
 - **Thành phần:** `TimelineSegment.obs_scene_name` và `obs_scene_callback` trong `TimelineEngine`.
 - **Ranh giới:** Callback bất đồng bộ được inject từ `SystemContainer` — không kéo dependency trực tiếp của `OBSClient` vào domain timeline core.
 
 ## 14.5. Multi-Product Sequencer Engine
 - **Thành phần:** `ProductSequencer` (`autolive/engines/product_sequencer.py`).
 - **Cơ chế:** Kết nối `ProductQueueEngine.rotate_to_next_product()` (được bảo vệ bởi State Machine FSM) với `CampaignGenerator` để tự động chuyển sản phẩm, nạp kịch bản mới và ghim giỏ hàng định kỳ mà không cần can thiệp thủ công.

