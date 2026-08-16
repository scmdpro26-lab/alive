"""
Application Lifecycle Container: Coordinates global runtime instances and commerce engines.
"""

from typing import Optional

from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product, SKUVariant, Promotion, SellingPoint, FAQItem
from autolive.domain.models import (
    LiveProduct,
    ProductVariant as DomainVariant,
    ProductContent,
    ProductScript,
    ObjectionHandling,
    ProductMetrics,
    ProductLifecycleState,
    ProductPinState,
    ProductCommerceState,
    ProductInventoryState,
)
from autolive.domain.bus import LiveEventBus
from autolive.director.director import LiveDirector
from autolive.director.sales_director import AISalesDirector
from autolive.policy.policy_guard import PolicyEngineGuard
from autolive.engines.queue_engine import ProductQueueEngine
from autolive.execution.gateway import ExecutionGateway
from autolive.execution.audio_executor import AudioExecutor
from autolive.execution.mc_executor import MCExecutor
from autolive.execution.obs_executor import OBSExecutor
from autolive.integrations.tts.mock_tts_provider import MockTTSProvider
from autolive.integrations.vnyan.mock_vnyan_adapter import MockVNyanAdapter
from autolive.integrations.obs.obs_ws_adapter import OBSWebSocketAdapter
from autolive.integrations.tiktok.mock_adapter import MockTikTokAdapter
from autolive.adapters.simulated_adapter import SimulatedCommerceAdapter
from autolive.engines.product_engine import ProductEngine
from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment
from autolive.engines.show_engine import ShowEngine
from autolive.engines.video_manager import VideoManager
from autolive.engines.campaign_generator import CampaignGenerator
from autolive.brain.brain import LiveBrain


class SystemContainer:
    """
    Dependency Injection Container holding initialized system components for v4.0.
    """

    def __init__(self):
        # 1. State & Event Buses
        self.state: ShowState = ShowState()
        self.event_bus = LiveEventBus()
        self.live_event_bus = self.event_bus

        # 2. Commerce & Governance Engines
        self.policy_guard = PolicyEngineGuard(min_margin_percent=20.0, max_sale_duration_s=300.0, operating_mode="AUTONOMOUS")
        self.queue_engine = ProductQueueEngine(event_bus=self.live_event_bus)
        self.sales_director = AISalesDirector(
            queue_engine=self.queue_engine,
            policy_guard=self.policy_guard,
            event_bus=self.live_event_bus,
        )

        # 3. Director & Execution Gateway
        self.director: LiveDirector = LiveDirector()
        self.gateway: ExecutionGateway = ExecutionGateway(
            self.director,
            state_provider=lambda: self.state,
        )

        # 4. Integrations & Adapters
        self.tts_provider = MockTTSProvider(synthesis_delay_s=0.005)
        self.vnyan_adapter = MockVNyanAdapter()
        self.obs_client = OBSWebSocketAdapter(host="localhost", port=4455)
        self.tiktok_adapter = MockTikTokAdapter()
        self.simulated_adapter = SimulatedCommerceAdapter()

        # 5. Executors
        self.audio_exec = AudioExecutor(self.tts_provider)
        self.mc_exec = MCExecutor(self.vnyan_adapter)
        self.obs_exec = OBSExecutor(self.obs_client)

        self.gateway.register_executor(self.audio_exec)
        self.gateway.register_executor(self.mc_exec)
        self.gateway.register_executor(self.obs_exec)

        # 6. Legacy Engines & Helpers
        self.product_engine = ProductEngine()
        self.show_engine = ShowEngine("SHOW_PROD_01")
        self.video_manager = VideoManager()
        self.campaign_generator = CampaignGenerator()
        self.timeline_engine = TimelineEngine(self.gateway)

        # 7. Live Brain
        self.brain = LiveBrain(
            event_bus=self.event_bus,
            gateway=self.gateway,
            state_provider=lambda: self.state,
            product_provider=lambda: self.product_engine.get_active_product(),
        )

        # Seed initial commerce catalog & timeline
        self._seed_sample_data()

    def _seed_sample_data(self):
        # 1. Seed Legacy Products (backward compatibility)
        polo_legacy = Product(
            product_id="SKU_POLO_01",
            name="Áo Polo Thể Thao Cao Cấp",
            base_price=299000.0,
            cta_text="Bấm giỏ hàng nhận mã giảm giá 35% ngay!",
            variants=[
                SKUVariant("SKU_L_BLACK", "L", "Đen", stock=15, price=299000.0, discount_price=194350.0),
                SKUVariant("SKU_M_BLACK", "M", "Đen", stock=8, price=299000.0, discount_price=194350.0),
            ],
            promotions=[Promotion("PR_FLASH_35", "Flash Sale 35%", discount_percent=35.0)],
            description="Áo Polo nam phong cách thể thao lịch lãm",
        )
        jean_legacy = Product(
            product_id="SKU_JEAN_02",
            name="Quần Jean Nam Co Giãn",
            base_price=399000.0,
            cta_text="Đặt hàng ngay hôm nay để được freeship!",
            variants=[
                SKUVariant("SKU_J_30", "30", "Xanh Đậm", stock=20, price=399000.0, discount_price=299000.0),
            ],
            promotions=[Promotion("PR_PROMO_25", "Giảm 25%", discount_percent=25.0)],
            description="Quần jean nam co giãn mềm mại, bền màu",
        )
        self.product_engine.add_product(polo_legacy)
        self.product_engine.add_product(jean_legacy)

        # 2. Seed v4.0 LiveProduct Queue
        polo_v4 = LiveProduct(
            product_id="SKU_POLO_01",
            name="Áo Polo Thể Thao Cao Cấp",
            category="Thời Trang Nam",
            base_price_vnd=299000,
            floor_price_vnd=150000,
            variants=[
                DomainVariant("SKU_P_L", "POLO-BLK-L", "Áo Polo Đen Size L", price_vnd=299000, discount_price_vnd=194000, stock=15, size="L", color="Đen"),
                DomainVariant("SKU_P_M", "POLO-BLK-M", "Áo Polo Đen Size M", price_vnd=299000, discount_price_vnd=194000, stock=8, size="M", color="Đen"),
            ],
            content=ProductContent(
                hook_video_url="/assets/videos/video1.mp4",
                broll_video_url="/assets/videos/1.mp4",
                tryon_video_url="/assets/videos/2.mp4",
                cta_video_url="/assets/videos/3.mp4",
                thumbnail_url="/assets/images/polo.jpg",
            ),
            script=ProductScript(
                hook_script="Dạ em chào toàn thể quý anh chị đang theo dõi livestream của shop!",
                feature_script="Mời các bác cùng xem cận cảnh chất vải cotton cá sấu co giãn 4 chiều không nhăn xù lông này nha!",
                tryon_script="Người mẫu bên em 1m75 nặng 68kg đang mặc size L cực kỳ tôn dáng và sang trọng ạ!",
                fomo_cta_script="Duy nhất hôm nay giảm 35%, chỉ còn 194k, các bác bấm ngay góc trái màn hình để đặt hàng nhé!",
                key_selling_points=["Chất liệu Cotton Cá Sấu", "Co giãn 4 chiều", "Không xù lông"],
                objection_handlings=[
                    ObjectionHandling("giá", "PRICE_TOO_HIGH", "Dạ đây là giá xuất xưởng trực tiếp độc quyền trên live hôm nay rồi ạ!"),
                    ObjectionHandling("size", "SIZE_QUERY", "Dạ áo bên em chuẩn form từ 50kg đến 85kg các bác nhé!"),
                ],
            ),
            metrics=ProductMetrics(impressions=250, derived_clicks=48, derived_cart_opens=24, orders_created=8, orders_paid=6, revenue_vnd=1164000),
            lifecycle_state=ProductLifecycleState.ACTIVE,
            presentation_state=ProductPinState.PINNED,
            commerce_state=ProductCommerceState.FLASH_SALE,
            active_discount_percent=35,
        )

        jean_v4 = LiveProduct(
            product_id="SKU_JEAN_02",
            name="Quần Jean Nam Co Giãn 4 Chiều",
            category="Thời Trang Nam",
            base_price_vnd=399000,
            floor_price_vnd=240000,
            variants=[
                DomainVariant("SKU_J_30", "JEAN-30", "Quần Jean Size 30", price_vnd=399000, discount_price_vnd=299000, stock=20, size="30", color="Xanh Đậm"),
                DomainVariant("SKU_J_31", "JEAN-31", "Quần Jean Size 31", price_vnd=399000, discount_price_vnd=299000, stock=12, size="31", color="Xanh Đậm"),
            ],
            content=ProductContent(
                hook_video_url="/assets/videos/2.mp4",
                broll_video_url="/assets/videos/1.mp4",
                tryon_video_url="/assets/videos/2.mp4",
                cta_video_url="/assets/videos/3.mp4",
            ),
            script=ProductScript(
                hook_script="Tiếp theo shop lên siêu phẩm quần Jean co giãn cao cấp!",
                feature_script="Chất jean denim mềm mại, đàn hồi cực tốt, giặt máy không phai màu.",
                tryon_script="Form slim-fit vừa vặn, tôn dáng lịch sự.",
                fomo_cta_script="Ưu đãi giảm 25% duy nhất trong phiên live này!",
            ),
            metrics=ProductMetrics(impressions=120, derived_clicks=15, derived_cart_opens=8, orders_created=2, orders_paid=2, revenue_vnd=598000),
            lifecycle_state=ProductLifecycleState.QUEUED,
        )

        jacket_v4 = LiveProduct(
            product_id="SKU_JACKET_03",
            name="Áo Khoác Gió Nam Chống Nước Lá Sen",
            category="Thời Trang Nam",
            base_price_vnd=450000,
            floor_price_vnd=280000,
            variants=[
                DomainVariant("SKU_JK_L", "JKT-L", "Áo Khoác Gió Size L", price_vnd=450000, discount_price_vnd=315000, stock=10, size="L", color="Đen"),
            ],
            content=ProductContent(
                hook_video_url="/assets/videos/3.mp4",
                broll_video_url="/assets/videos/video1.mp4",
                tryon_video_url="/assets/videos/2.mp4",
                cta_video_url="/assets/videos/3.mp4",
            ),
            script=ProductScript(
                hook_script="Áo khoác gió siêu phẩm mùa thu đông chống nước tuyệt đối!",
                feature_script="Hiệu ứng lá sen trượt nước 100%, lót nỉ ấm áp.",
                tryon_script="Khóa zip chống gỉ mượt mà.",
                fomo_cta_script="Chỉ còn 10 chiếc cuối cùng!",
            ),
            metrics=ProductMetrics(),
            lifecycle_state=ProductLifecycleState.QUEUED,
        )

        # Enqueue in LiveProductQueue
        self.queue_engine._queue = self.queue_engine._queue.enqueue(polo_v4)
        self.queue_engine._queue = self.queue_engine._queue.enqueue(jean_v4)
        self.queue_engine._queue = self.queue_engine._queue.enqueue(jacket_v4)
        self.queue_engine._queue = self.queue_engine._queue.pin_product("SKU_POLO_01")
        self.queue_engine._queue = self.queue_engine._queue.activate_product("SKU_POLO_01")

        # 3. Setup Show State and Timeline Segments
        self.state = self.show_engine.start_show(self.state)
        self.state = self.product_engine.set_active_product("SKU_POLO_01", self.state)

        segments = [
            TimelineSegment(
                segment_id="seg_1",
                title="1. Lời Chào & Mở Đầu (Hook)",
                script_text="Dạ em chào toàn thể quý anh chị đang theo dõi livestream của shop!",
                duration_s=3.0,
                video_url="/assets/videos/video1.mp4",
                broll_layout="FULL_SCREEN",
            ),
            TimelineSegment(
                segment_id="seg_2",
                title="2. Giới Thiệu Cận Cảnh Chất Vải (Body B-Roll)",
                script_text="Mời các bác cùng xem cận cảnh chất vải cotton cá sấu co giãn 4 chiều không nhăn xù lông này nha!",
                duration_s=4.5,
                video_url="/assets/videos/1.mp4",
                broll_layout="FULL_SCREEN",
            ),
            TimelineSegment(
                segment_id="seg_3",
                title="3. Người Mẫu Mặc Thử Lên Form (Body Try-On)",
                script_text="Người mẫu bên em 1m75 nặng 68kg đang mặc size L cực kỳ tôn dáng và sang trọng ạ!",
                duration_s=4.0,
                video_url="/assets/videos/2.mp4",
                broll_layout="FULL_SCREEN",
            ),
            TimelineSegment(
                segment_id="seg_4",
                title="4. Kêu Gọi Mua Hàng & Flash Sale (CTA)",
                script_text="Duy nhất hôm nay giảm 35%, chỉ còn 194k, các bác bấm ngay góc trái màn hình để đặt hàng nhé!",
                duration_s=3.5,
                video_url="/assets/videos/3.mp4",
                broll_layout="FULL_SCREEN",
            ),
        ]
        self.timeline_engine.set_segments(segments)


# Global singleton
system = SystemContainer()
