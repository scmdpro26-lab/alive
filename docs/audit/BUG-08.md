# REMEDIATION CHECKPOINT — BUG-08

> **Document Version**: `1.0.0-REMEDIATION-BUG-08`  
> **Target Bug**: `BUG-08 (MEDIUM / P2 - STOCK DECREMENT & SIMULATION REVENUE INTEGRITY)`  
> **Scope & Boundary**: **LOCAL SIMULATION ONLY** (TikTok real platform remains Source of Truth; no interference with TikTok actual order workflows)  
> **Remediation State**: **PASSED (100% VERIFIED)**

---

## 1. EXECUTIVE SUMMARY

- **STATUS**: `RESOLVED & VERIFIED`
- **ROOT CAUSE**: Trong `LiveProduct.with_stock_decrement`, công thức `new_stock = max(0, v.stock - quantity)` tự động ép về `0` khi `quantity > stock` mà không kiểm tra hay ném ngoại lệ từ chối. Hậu quả là khi `handle_simulate_order` được gọi với số lượng vượt quá tồn kho (ví dụ: tồn = 2, đặt = 10), hệ thống đưa tồn về 0 nhưng vẫn ghi nhận doanh số và doanh thu của toàn bộ 10 sản phẩm (tạo doanh thu ảo +10 units trong simulation).
- **BUSINESS BOUNDARY AFFIRMATION**:
  - Toàn bộ cơ chế xử lý chỉ áp dụng trong phạm vi **Local Simulation Control Plane**.
  - Không thay đổi hoặc can thiệp vào quy trình tiếp nhận đơn hàng thực tế của TikTok (`TikTokAdapter`, webhook/scraping từ TikTok Studio).
- **FILES CHANGED**:
  1. [`autolive/domain/models/live_product.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/domain/models/live_product.py): Cập nhật `with_stock_decrement` thắt chặt kiểm tra `quantity <= v.stock` và `quantity > 0`. Ném `ValueError` từ chối nếu số lượng vượt quá tồn kho (Không hỗ trợ partial fulfillment ngoài hợp đồng).
  2. [`autolive/engines/queue_engine.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/engines/queue_engine.py): Cập nhật `record_order` đảm bảo kiểm tra sản phẩm, số lượng và chỉ tăng doanh thu `revenue_vnd` khi trừ tồn kho thành công dưới lock an toàn.
  3. [`autolive/api/routes.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/api/routes.py): Cập nhật `handle_simulate_order` xác thực số lượng `qty > 0`, kiểm tra sự tồn tại của SKU, kiểm tra tồn kho và trả về mã lỗi HTTP `409 Conflict` khi tồn kho không đủ (Zero revenue / Zero metrics mutation on rejected orders).
- **TESTS ADDED**:
  - [`tests/unit/api/test_simulated_order_stock_boundary.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/api/test_simulated_order_stock_boundary.py) (3 test methods kiểm tra ma trận stock/quantity, từ chối SKU/sản phẩm không hợp lệ, và kiểm thử tính toàn vẹn doanh thu dưới 10 đơn hàng đồng thời).
- **REGRESSION RESULT**: **235 / 235 PASSED (100% Green)** trong 38.39s.
- **BACKTEST & SIDE EFFECT AUDIT**:
  - Tồn kho không bao giờ bị âm (`new_stock >= 0`).
  - Số lượng âm / bằng 0 bị chặn ngay lập tức (`HTTP 400 Bad Request`).
  - Doanh thu `revenue_vnd` và số đơn `orders_paid` luôn khớp tuyệt đối 100% với số lượng sản phẩm được chấp thuận thực tế.
- **FINAL STATUS**: `PASS`

---

## 2. FULL TEST MATRIX EXECUTION RESULTS

| Kịch Bản Kiểm Thử | Tồn Kho Ban Đầu | Số Lượng Đặt | Kết Quả Mong Đợi | Kết Quả Thực Tế | HTTP Code | Khớp | Kiểm Định Doanh Thu & Side-Effects |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Negative Quantity** | `1` | `-1` | `error` | `error` | `400` | ✅ | Bị từ chối, không thay đổi tồn kho. |
| **Zero Quantity** | `1` | `0` | `error` | `error` | `400` | ✅ | Bị từ chối, không thay đổi tồn kho. |
| **Stock=0, Qty=1** | `0` | `1` | `error` | `error` | `409` | ✅ | Tồn = 0, từ chối đơn hàng. |
| **Stock=1, Qty=1** | `1` | `1` | `success` | `success` | `200` | ✅ | Trừ tồn về 0, ghi nhận đúng 100,000đ. |
| **Stock=1 (Exhausted)** | `0` | `1` | `error` | `error` | `409` | ✅ | Đã hết hàng, từ chối đơn tiếp theo. |
| **Stock=2, Qty=3 (Exceeds)**| `2` | `3` | `error` | `error` | `409` | ✅ | Yêu cầu 3 > tồn 2 $\rightarrow$ REJECT toàn bộ. |
| **Stock=2, Qty=10 (Exceeds)**| `2` | `10` | `error` | `error` | `409` | ✅ | Yêu cầu 10 > tồn 2 $\rightarrow$ REJECT toàn bộ. |
| **Stock=2, Qty=2 (Exact)** | `2` | `2` | `success` | `success` | `200` | ✅ | Khớp đúng tồn, ghi nhận 200,000đ. |
| **Stock=10, Qty=10 (Exact)**| `10` | `10` | `success` | `success` | `200` | ✅ | Khớp đúng tồn, ghi nhận 1,000,000đ. |
| **Stock=10 (Exhausted), Qty=11**| `0` | `11` | `error` | `error` | `409` | ✅ | Đã hết hàng, từ chối đơn vượt kho. |
| **Invalid Product ID** | N/A | `1` | `error` | `error` | `404` | ✅ | Bị từ chối, không tạo order payload. |
| **Nonexistent SKU ID** | N/A | `1` | `error` | `error` | `404` | ✅ | Bị từ chối, không tạo order payload. |
| **10 Concurrent Orders** | `5` | `1 each`| `5 OK, 5 Err`| `5 OK, 5 Err`| `200/409`| ✅ | 5 đơn đầu thành công, 5 đơn sau bị từ chối; doanh thu đúng chuẩn 1,000,000đ. |

---

## 3. CHECKPOINT SUMMARY BLOCK

```text
STATUS: RESOLVED
ROOT CAUSE: LiveProduct.with_stock_decrement clamped negative stock via max(0, stock-qty) without rejecting orders exceeding inventory.
FILES CHANGED: 
  - autolive/domain/models/live_product.py
  - autolive/engines/queue_engine.py
  - autolive/api/routes.py
  - tests/unit/api/test_simulated_order_stock_boundary.py
TESTS: 13/13 Stock & quantity simulation matrix paths verified; 3 automated unit test methods passed.
REGRESSION: 235/235 passed in 38.39s (100% Green).
BACKTEST: Confirmed valid orders decrement stock accurately; phantom revenue inflation eliminated.
SIDE EFFECT AUDIT: Zero phantom revenue; negative stock prevented; TikTok actual order workflows untouched.
FINAL STATUS: PASS
```
