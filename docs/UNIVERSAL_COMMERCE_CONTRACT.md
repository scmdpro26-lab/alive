# UNIVERSAL COMMERCE CONTRACT (HỢP ĐỒNG THƯƠNG MẠI CHUẨN HÓA)

> **Mục tiêu:** Chuẩn hóa toàn bộ dữ liệu trao đổi giữa **Layer 1 (Commerce Brain)** và **Layer 3 (Platform Adapters)**, đảm bảo hệ thống có thể tích hợp bất kỳ sàn thương mại điện tử nào (TikTok Shop, Zalo MiniApp, Facebook Live Shopping, YouTube Shopping, Shopee Live) mà không làm biến đổi lõi xử lý.

---

## 1. MÔ HÌNH DỮ LIỆU CHUẨN HÓA (NORMALIZED DATA MODELS)

Mọi Platform Adapter bắt buộc phải chuyển đổi dữ liệu gốc (Raw JSON / Protobuf / Webhook) thành các Data Models chuẩn hóa sau trước khi đưa vào Event Bus:

### 1.1 Normalized Comment Event (`ViewerCommentEvent`)
```python
@dataclass(frozen=True)
class ViewerCommentEvent:
    viewer_id: str          # ID người xem chuẩn hóa
    nickname: str           # Tên hiển thị
    message: str            # Nội dung bình luận đã được làm sạch XSS/Spam
    timestamp: float        # Thời gian phát sinh (Unix timestamp)
    badge: str = ""         # Danh hiệu (VIP, Top Fan, Người mua hàng)
    is_vip: bool = False    # Cờ ưu tiên phản hồi
```

### 1.2 Normalized Order Event (`OrderWebhookPayload`)
```python
@dataclass(frozen=True)
class OrderWebhookPayload:
    order_id: str           # Mã đơn hàng duy nhất trên sàn
    product_id: str         # Mã sản phẩm nội bộ (A-Live SKU ID)
    sku_id: str             # Mã biến thể cụ thể (Size, Màu)
    quantity: int           # Số lượng mua (bắt buộc > 0)
    total_amount_vnd: int   # Tổng giá trị đơn hàng thực thanh toán
    buyer_nickname: str     # Tên người mua hiển thị để MC chúc mừng
    status: str             # Trạng thái: CREATED, UNPAID, PAID, CANCELLED
    timestamp: float        # Thời gian tạo đơn
    signature_verified: bool = True # Chữ ký bảo mật HMAC-SHA256
```

### 1.3 Normalized Product Pin Result (`HighlightResult`)
```python
@dataclass(frozen=True)
class HighlightResult:
    capability: HighlightCapability  # SUPPORTED, UNSUPPORTED, PENDING_OPERATOR_ACTION
    product_id: str                  # Mã sản phẩm
    is_pinned: bool                  # Trạng thái ghim thực tế
    message: str                     # Thông điệp phản hồi
    timestamp: float = 0.0           # Thời gian xác nhận
```

---

## 2. GIAO DIỆN HỢP ĐỒNG NỀN TẢNG (`CommercePlatformPort`)

Mọi Platform Adapter (TikTok, Zalo, Facebook, YouTube) bắt buộc phải cài đặt 7 phương thức cốt lõi:

```python
class CommercePlatformPort(ABC):
    @abstractmethod
    async def fetch_catalog(self) -> List[Dict[str, Any]]:
        """Lấy danh mục sản phẩm trưng bày chuẩn bị cho phiên Live."""
        pass

    @abstractmethod
    async def sync_inventory(self, product_id: str, sku_id: str) -> int:
        """Đồng bộ số lượng tồn kho thực tế của SKU trên sàn."""
        pass

    @abstractmethod
    async def request_product_highlight(self, product_id: str) -> HighlightResult:
        """Ghim sản phẩm lên giỏ hàng màn hình livestream."""
        pass

    @abstractmethod
    async def request_product_unpin(self, product_id: str) -> HighlightResult:
        """Gỡ ghim sản phẩm khỏi màn hình livestream."""
        pass

    @abstractmethod
    async def fetch_recent_orders(self, since_timestamp: float) -> List[OrderWebhookPayload]:
        """Đối soát danh sách đơn hàng đã thanh toán thành công."""
        pass

    @abstractmethod
    async def start_event_listener(self) -> None:
        """Bắt đầu lắng nghe bình luận, lượt tim, quà tặng thời gian thực."""
        pass

    @abstractmethod
    async def stop_event_listener(self) -> None:
        """Dừng lắng nghe sự kiện khi kết thúc phiên live."""
        pass
```

---

## 3. NGUYÊN TẮC BẢO MẬT & BẤT BIẾN (SECURITY & INVARIANTS)

1. **Protobuf/Raw API Boundary:** Mọi thư viện bên thứ ba (TikTokProtobuf, FacebookGraphAPI, ZaloSDK) phải được bao bọc tuyệt đối bên trong thư mục `autolive/integrations/`. Không để lọt các đối tượng raw vào `autolive/domain/` hay `autolive/brain/`.
2. **ACID & Idempotency:** Xử lý đơn hàng từ Webhook sàn bắt buộc phải thông qua cơ chế chống trùng lặp `ON CONFLICT(order_id) DO NOTHING` và ghi nhận vào `orders_ledger` trước khi kích hoạt ăn mừng (`CELEBRATE`).
3. **No False Scarcity:** Khi sàn thông báo số lượng tồn kho `available_stock == 0`, hệ thống tự động khóa tính năng kêu gọi mua gấp (`FOMO_CTA`) và chuyển trạng thái sang `SOLD_OUT`.
