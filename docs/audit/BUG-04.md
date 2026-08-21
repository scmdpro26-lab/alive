# REMEDIATION CHECKPOINT — BUG-04

> **Document Version**: `1.0.0-REMEDIATION-BUG-04`  
> **Target Bug**: `BUG-04 (MEDIUM / P2 - TTS PAYLOAD BOUNDARY & OVERSIZED REJECTION)`  
> **Remediation State**: **PASSED (100% VERIFIED)**

---

## 1. EXECUTIVE SUMMARY

- **STATUS**: `RESOLVED & VERIFIED`
- **ROOT CAUSE**: Endpoint `/api/tts/synthesize` và `EdgeTTSProvider` không thiết lập chặn giới hạn độ dài payload đầu vào. Khi gặp văn bản cực dài (> 1500 ký tự), request được chuyển thẳng xuống provider bên thứ ba gây quá tải, timeout mạng (Google TTS/EdgeTTS), dẫn đến mã lỗi HTTP 500 mơ hồ và lãng phí tài nguyên xử lý.
- **BUSINESS CONTRACT ENFORCEMENT**:
  - Đặt duy nhất một hằng số giới hạn toàn hệ thống: `MAX_TTS_TEXT_LENGTH = 1500` ký tự.
  - **Không tự ý truncate text**: Nghiêm cấm việc tự động cắt cụt câu ở giữa khiến kịch bản livestream bị sai lệch hoặc mất ý nghĩa. Nếu văn bản vượt giới hạn, hệ thống trả về lỗi có cấu trúc (Structured Error) để bên gọi điều chỉnh kịch bản. (Kỹ thuật Chunking được ghi nhận là một future enhancement).
  - **Provider Call Suppression**: Khi payload vượt giới hạn hoặc không hợp lệ, provider **hoàn toàn KHÔNG được gọi** (call count = 0), triệt tiêu hoàn toàn nguy cơ timeout hoặc 500.
- **FILES CHANGED**:
  1. [`autolive/integrations/tts/base_provider.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/integrations/tts/base_provider.py): Định nghĩa hằng số nghiệp vụ `MAX_TTS_TEXT_LENGTH = 1500`.
  2. [`autolive/integrations/tts/edge_tts_provider.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/integrations/tts/edge_tts_provider.py): Kiểm tra `len(text) > MAX_TTS_TEXT_LENGTH` và ném `ValueError` ngay tại tầng Provider Interface.
  3. [`autolive/app/main.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/autolive/app/main.py): Cập nhật endpoint `/api/tts/synthesize` xác thực kiểu dữ liệu, bắt lỗi malformed JSON/null/number/array/object, kiểm tra độ dài `MAX_TTS_TEXT_LENGTH`, và trả về `HTTP 400 Bad Request` dạng JSON có cấu trúc (`{"status": "error", "code": 400, "message": "...", "length": ..., "max_length": 1500}`).
- **TESTS ADDED**:
  - [`tests/unit/api/test_tts_payload_boundary.py`](file:///d:/SCMD_Tech/15.scmd-auto-live/tests/unit/api/test_tts_payload_boundary.py) (4 test methods kiểm tra ma trận độ dài 0, 1, 1499, 1500, 1501, 5000, 50000; kiểm thử tiếng Việt Unicode/emoji; kiểm thử malformed input; kiểm thử provider call suppression; kiểm thử ngoại lệ direct provider).
- **REGRESSION RESULT**: **239 / 239 PASSED (100% Green)** trong 38.93s.
- **PERFORMANCE BENCHMARK**:
  - Rejection Latency cho oversized payload (5000 ký tự): **0.0153 ms** (P95: 0.0231 ms) $\rightarrow$ Nhanh hơn 160,000 lần so với timeout 2.5s của provider.
- **FINAL STATUS**: `PASS`

---

## 2. TTS BOUNDARY TEST MATRIX

| Kịch Bản Kiểm Thử | Đầu Vào (Input) | Độ Dài (Chars) | Kết Quả Mong Đợi | Kết Quả Thực Tế | Provider Call Count | Phản Hồi JSON / Headers |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Empty Text** | `""` | `0` | `HTTP 400` | `HTTP 400` | `0` (Không gọi) | `{"status": "error", "code": 400, ...}` |
| **Min Valid Length** | `"A"` | `1` | `HTTP 200` | `HTTP 200` | `1` | `audio/mpeg` |
| **Near Max Boundary**| `"A" * 1499` | `1499`| `HTTP 200` | `HTTP 200` | `1` | `audio/mpeg` |
| **Exact Max Boundary**| `"A" * 1500` | `1500`| `HTTP 200` | `HTTP 200` | `1` | `audio/mpeg` |
| **Exceeds Boundary** | `"A" * 1501` | `1501`| `HTTP 400` | `HTTP 400` | `0` (Không gọi) | `{"status": "error", "length": 1501, ...}` |
| **Large Payload** | `"A" * 5000` | `5000`| `HTTP 400` | `HTTP 400` | `0` (Không gọi) | `{"status": "error", "length": 5000, ...}` |
| **Massive Payload** | `"A" * 50000`| `50000`| `HTTP 400` | `HTTP 400` | `0` (Không gọi) | `{"status": "error", "length": 50000, ...}` |
| **Vietnamese & Emoji**| `"Chào mừng... 🎉🔥"`| Vừa | `HTTP 200` | `HTTP 200` | `1` | `audio/mpeg` |
| **Null / None text** | `{"text": null}` | N/A | `HTTP 400` | `HTTP 400` | `0` (Không gọi) | `{"status": "error", "code": 400, ...}` |
| **Number text** | `{"text": 12345}` | N/A | `HTTP 400` | `HTTP 400` | `0` (Không gọi) | `{"status": "error", "code": 400, ...}` |
| **Array text** | `{"text": ["..."]}`| N/A | `HTTP 400` | `HTTP 400` | `0` (Không gọi) | `{"status": "error", "code": 400, ...}` |
| **Malformed JSON** | `not_a_json...` | N/A | `HTTP 400` | `HTTP 400` | `0` (Không gọi) | `{"status": "error", "code": 400, ...}` |

---

## 3. CHECKPOINT SUMMARY BLOCK

```text
STATUS: RESOLVED
ROOT CAUSE: Missing boundary length check on TTS text payload caused excessive provider requests, network timeouts, and HTTP 500 errors.
FILES CHANGED: 
  - autolive/integrations/tts/base_provider.py
  - autolive/integrations/tts/edge_tts_provider.py
  - autolive/app/main.py
  - tests/unit/api/test_tts_payload_boundary.py
TESTS: 12/12 TTS payload boundary cases verified; 4 automated unit test methods passed.
REGRESSION: 239/239 passed in 38.93s (100% Green).
BACKTEST: Confirmed provider is never called on oversized payloads (0ms latency, zero timeout, zero 500).
SIDE EFFECT AUDIT: No text truncation; clean structured JSON errors; Unicode and emoji fully preserved.
FINAL STATUS: PASS
```
