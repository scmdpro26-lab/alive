# REMEDIATION CHECKPOINT — BUG-03

> **Document Version**: `1.0.0-REMEDIATION-BUG-03`  
> **Target Bug**: `BUG-03 (HIGH / P1 - COMMERCE FSM IDEMPOTENCY & EXTENSION)`  
> **Remediation State**: **PASSED (100% VERIFIED)**

---

## 1. EXECUTIVE SUMMARY

- **STATUS**: `RESOLVED & VERIFIED`
- **ROOT CAUSE**: Bảng `ProductCommerceFSM.ALLOWED_TRANSITIONS` thiếu các bước chuyển tự thân (self-transitions) hợp lệ như `FLASH_SALE -> FLASH_SALE`, `STANDARD_PRICE -> STANDARD_PRICE`, `CLEARANCE_DROP -> CLEARANCE_DROP`, và `PROMOTION_SCHEDULED -> PROMOTION_SCHEDULED`. Khi toán tử hoặc AI cố gắng cập nhật mức chiết khấu (ví dụ 20% $\rightarrow$ 40%), gia hạn thời gian, hoặc gửi lại yêu cầu Flash Sale giống hệt, FSM đã ném ngoại lệ `IllegalCommerceTransitionError`.
- **FILES CHANGED**:
  1. [`autolive/domain/state_machine/commerce_fsm.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/domain/state_machine/commerce_fsm.py): Bổ sung các self-transitions có kiểm soát vào `ALLOWED_TRANSITIONS` để cho phép cập nhật cùng trạng thái thương mại một cách mượt mà và đảm bảo tính Idempotency.
- **TESTS ADDED**:
  - [`tests/unit/domain/test_commerce_fsm_boundary.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/domain/test_commerce_fsm_boundary.py) (3 test methods kiểm tra toàn diện: self-transition, cập nhật chiết khấu Flash Sale, gia hạn thời gian, idempotency, concurrent updates, và chặn các invalid transitions).
- **REGRESSION RESULT**: **232 / 232 PASSED (100% Green)** trong 36.59s.
- **BACKTEST & SIDE EFFECT AUDIT**:
  - `FLASH_SALE -> FLASH_SALE`: Cập nhật chiết khấu (20% $\rightarrow$ 40%) thành công, giá mới được tính toán chính xác, không ném lỗi FSM.
  - Gia hạn thời lượng Flash Sale: Hoạt động chuẩn xác.
  - Trùng lặp yêu cầu giống hệt (Duplicate command): Giữ vững trạng thái hiện tại, không gây sai lệch dữ liệu hay trùng lặp action ngoài hợp đồng.
  - Chặn các transition bất hợp pháp: Các cặp chuyển đổi như `CLEARANCE_DROP -> FLASH_SALE` hay `CLEARANCE_DROP -> PROMOTION_SCHEDULED` vẫn bị chặn nghiêm ngặt bằng `IllegalCommerceTransitionError` (Idempotency $\neq$ Allow everything).
- **FINAL STATUS**: `PASS`

---

## 2. COMMERCE FSM TRANSITION MATRIX

| Trạng Thái Nguồn (From) | Trạng Thái Đích (To) | Kết Quả Mong Đợi | Kết Quả Thực Tế | Khớp | Phân Loại Nghiệp Vụ |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `STANDARD_PRICE` | `STANDARD_PRICE` | `ALLOW` | `ALLOW` | ✅ | Idempotent Base Price |
| `STANDARD_PRICE` | `FLASH_SALE` | `ALLOW` | `ALLOW` | ✅ | Kích hoạt Flash Sale |
| `STANDARD_PRICE` | `CLEARANCE_DROP` | `ALLOW` | `ALLOW` | ✅ | Giảm giá xả kho |
| `PROMOTION_SCHEDULED`| `PROMOTION_SCHEDULED`| `ALLOW` | `ALLOW` | ✅ | Cập nhật lịch khuyến mãi |
| `PROMOTION_SCHEDULED`| `FLASH_SALE` | `ALLOW` | `ALLOW` | ✅ | Chuyển từ hẹn giờ sang chạy |
| `PROMOTION_SCHEDULED`| `STANDARD_PRICE` | `ALLOW` | `ALLOW` | ✅ | Hủy lịch khuyến mãi |
| `FLASH_SALE` | `FLASH_SALE` | `ALLOW` | `ALLOW` | ✅ | Cập nhật / Gia hạn Flash Sale |
| `FLASH_SALE` | `STANDARD_PRICE` | `ALLOW` | `ALLOW` | ✅ | Kết thúc Flash Sale |
| `FLASH_SALE` | `CLEARANCE_DROP` | `ALLOW` | `ALLOW` | ✅ | Chuyển sang xả kho sâu hơn |
| `CLEARANCE_DROP` | `CLEARANCE_DROP` | `ALLOW` | `ALLOW` | ✅ | Cập nhật mức xả kho |
| `CLEARANCE_DROP` | `STANDARD_PRICE` | `ALLOW` | `ALLOW` | ✅ | Khôi phục giá gốc |
| `CLEARANCE_DROP` | `FLASH_SALE` | `DENY` | `DENY` | ✅ | **Bị Chặn** (Illegal Transition) |
| `CLEARANCE_DROP` | `PROMOTION_SCHEDULED`| `DENY` | `DENY` | ✅ | **Bị Chặn** (Illegal Transition) |

---

## 3. CHECKPOINT SUMMARY BLOCK

```text
STATUS: RESOLVED
ROOT CAUSE: ProductCommerceFSM lacked legitimate self-transitions in ALLOWED_TRANSITIONS table.
FILES CHANGED: autolive/domain/state_machine/commerce_fsm.py, tests/unit/domain/test_commerce_fsm_boundary.py
TESTS: 13/13 Commerce FSM matrix paths verified; 3 automated unit test methods passed.
REGRESSION: 232/232 passed in 36.59s (100% Green).
BACKTEST: Confirmed Flash Sale update, extension, and idempotency work without side-effect duplication.
SIDE EFFECT AUDIT: Zero duplicate actions created; illegal transitions strictly blocked.
FINAL STATUS: PASS
```
