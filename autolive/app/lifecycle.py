"""
Application Lifecycle Container: Coordinates global runtime instances and commerce engines.
"""


from typing import Optional, List, Dict, Any
from autolive.domain.state.show_state import ShowState
from autolive.domain.products.product import Product, SKUVariant, Promotion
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
from autolive.integrations.tts.edge_tts_provider import EdgeTTSProvider
from autolive.integrations.tts.resilient_provider import ResilientTTSProvider
from autolive.integrations.obs.obs_ws_adapter import OBSWebSocketAdapter
from autolive.adapters.simulated_adapter import SimulatedCommerceAdapter
from autolive.engines.product_engine import ProductEngine
from autolive.engines.timeline_engine import TimelineEngine, TimelineSegment
from autolive.engines.show_engine import ShowEngine
from autolive.engines.video_manager import VideoManager
from autolive.engines.campaign_generator import CampaignGenerator
from autolive.engines.product_sequencer import ProductSequencer, SequencerConfig
from autolive.engines.music_library import MusicEngine, MusicLibrary
from autolive.brain.brain import LiveBrain


class SystemContainer:
    """
    Dependency Injection Container holding initialized system components for v4.0.
    """

    def __init__(self, db_path: Optional[str] = None):
        # 1. State & Event Buses
        self.state: ShowState = ShowState()
        self.event_bus = LiveEventBus()
        self.live_event_bus = self.event_bus

        # Infrastructure / SQLite Storage
        from autolive.app.config import AppConfig
        self.config = AppConfig()
        effective_db_path = db_path or getattr(self.config, "db_path", "data/autolive.db")
        from autolive.infrastructure.storage.database import SqliteDatabaseManager
        from autolive.infrastructure.storage.repositories import (
            SqliteCatalogRepository,
            SqliteSessionRepository,
            SqliteOrderLedgerRepository,
            SqliteEventStore,
        )
        self.db = SqliteDatabaseManager(effective_db_path)
        self.db.initialize_schema()
        self.catalog_repo = SqliteCatalogRepository(self.db)
        self.session_repo = SqliteSessionRepository(self.db)
        self.order_ledger_repo = SqliteOrderLedgerRepository(self.db)
        self.event_store = SqliteEventStore(self.db)

        # 1b. Connect Activity Diary with Database
        from autolive.infrastructure.activity_logger import SystemActivityDiary
        SystemActivityDiary.get_instance().set_db_manager(self.db)

        # 2. Commerce & Governance Engines
        self.policy_guard = PolicyEngineGuard(min_margin_percent=20.0, max_sale_duration_s=300.0, operating_mode="AUTONOMOUS")
        self.queue_engine = ProductQueueEngine(event_bus=self.live_event_bus)

        # 3. Director & Execution Gateway
        self.director: LiveDirector = LiveDirector()
        self.gateway: ExecutionGateway = ExecutionGateway(
            self.director,
            state_provider=lambda: self.state,
        )

        self.sales_director = AISalesDirector(
            queue_engine=self.queue_engine,
            policy_guard=self.policy_guard,
            event_bus=self.live_event_bus,
            gateway=self.gateway,
        )

        # 4. Integrations & Adapters
        from autolive.app.config import AppConfig
        self.config = AppConfig()
        self.tts_provider = EdgeTTSProvider()
        from autolive.integrations.vnyan.real_adapter import RealVNyanAdapter
        self.vnyan_adapter = RealVNyanAdapter()
        self.obs_client = OBSWebSocketAdapter(
            host=self.config.obs_host,
            port=self.config.obs_port,
            password=self.config.obs_password,
        )
        from autolive.integrations.tiktok.real_adapter import RealTikTokLiveAdapter
        self.tiktok_adapter = RealTikTokLiveAdapter()
        self.tiktok_adapter.set_event_callback(self.event_bus.publish)
        self.simulated_adapter = SimulatedCommerceAdapter()

        # 5. Executors
        self.audio_exec = AudioExecutor(self.tts_provider)
        self.mc_exec = MCExecutor(self.vnyan_adapter)
        self.obs_exec = OBSExecutor(self.obs_client)
        from autolive.execution.commerce_executor import CommerceExecutor
        self.commerce_exec = CommerceExecutor(self.queue_engine, policy_guard=self.policy_guard)
        from autolive.execution.ui_executor import UIExecutor
        self.ui_exec = UIExecutor()

        self.gateway.register_executor(self.audio_exec)
        self.gateway.register_executor(self.mc_exec)
        self.gateway.register_executor(self.obs_exec)
        self.gateway.register_executor(self.commerce_exec)
        self.gateway.register_executor(self.ui_exec)

        # 6. Legacy Engines & Helpers
        self.product_engine = ProductEngine()
        self.show_engine = ShowEngine("SHOW_PROD_01")
        self.video_manager = VideoManager()
        self.campaign_generator = CampaignGenerator()
        self.timeline_engine = TimelineEngine(
            gateway=self.gateway,
            # [CẢI TIẾN 4] OBS scene auto-switch callback
            obs_scene_callback=self.obs_client.set_current_program_scene,
        )

        # [CẢI TIẾN 5] Multi-Product Sequencer (disabled by default — enable via API)
        self.product_sequencer = ProductSequencer(
            queue_engine=self.queue_engine,
            timeline_engine=self.timeline_engine,
            campaign_generator=self.campaign_generator,
            config=SequencerConfig(enabled=False, interval_s=480.0),
            policy_guard=self.policy_guard,
            gateway=self.gateway,
        )

        self.music_library = MusicLibrary()
        self.music_engine = MusicEngine()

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

        # Enqueue in LiveProductQueue and sync with SQLite Catalog Repo
        saved_products = self.catalog_repo.get_all_products() if hasattr(self, "catalog_repo") and self.catalog_repo else []
        if saved_products:
            for p in saved_products:
                self.queue_engine._queue = self.queue_engine._queue.enqueue(p)
            first_id = saved_products[0].product_id
            self.queue_engine._queue = self.queue_engine._queue.pin_product(first_id)
            self.queue_engine._queue = self.queue_engine._queue.activate_product(first_id)
        else:
            if hasattr(self, "catalog_repo") and self.catalog_repo:
                self.catalog_repo.save_product(polo_v4)
                self.catalog_repo.save_product(jean_v4)
                self.catalog_repo.save_product(jacket_v4)
            self.queue_engine._queue = self.queue_engine._queue.enqueue(polo_v4)
            self.queue_engine._queue = self.queue_engine._queue.enqueue(jean_v4)
            self.queue_engine._queue = self.queue_engine._queue.enqueue(jacket_v4)
            self.queue_engine._queue = self.queue_engine._queue.pin_product("SKU_POLO_01")
            self.queue_engine._queue = self.queue_engine._queue.activate_product("SKU_POLO_01")

        # 3. Setup Show State and Timeline Segments
        if hasattr(self, "session_repo") and self.session_repo:
            try:
                self.session_repo.save_session("LIVE_SESSION_01", status="LIVE")
            except Exception:
                pass
        self.state = self.show_engine.start_show(self.state)
        self.state = self.product_engine.set_active_product("SKU_POLO_01", self.state)

        # [CẢI TIẾN 3+4] Seed segments now carry script_variants (anti-repeat scrambler)
        # and obs_scene_name (OBS auto-switch). Backward compatible — fields are optional.
        segments = [
            TimelineSegment(
                segment_id="seg_1",
                title="1. Lời Chào & Mở Đầu (Hook)",
                script_text="Dạ em chào toàn thể quý anh chị đang theo dõi livestream của shop!",
                script_variants=(
                    "Dạ em chào toàn thể quý anh chị đang theo dõi livestream của shop!",
                    "Ơi cả nhà ơi! Shop mình đang live đây, mọi người ơi vào xem nào nào!",
                    "Xin chào tất cả mọi người! Cảm ơn các bạn đã ghé thăm livestream của shop hôm nay nha!",
                ),
                duration_s=3.0,
                video_url="/assets/videos/video1.mp4",
                broll_layout="FULL_SCREEN",
                obs_scene_name="SCENE_MAIN",
            ),
            TimelineSegment(
                segment_id="seg_2",
                title="2. Giới Thiệu Cận Cảnh Chất Vải (Body B-Roll)",
                script_text="Mời các bác cùng xem cận cảnh chất vải cotton cá sấu co giãn 4 chiều không nhăn xù lông này nha!",
                script_variants=(
                    "Mời các bác cùng xem cận cảnh chất vải cotton cá sấu co giãn 4 chiều không nhăn xù lông này nha!",
                    "Các bác nhìn vào đây đi nha! Chất vải cotton cá sấu mượt mà, co giãn 4 chiều, sờ vào mát lạnh siêu xịn!",
                    "Để em show cận cảnh chất liệu cho các bác xem nhé! Cotton co giãn 4 chiều, không xù lông, giặt máy thoải mái ạ!",
                ),
                duration_s=4.5,
                video_url="/assets/videos/1.mp4",
                broll_layout="FULL_SCREEN",
                obs_scene_name="SCENE_BROLL",
            ),
            TimelineSegment(
                segment_id="seg_3",
                title="3. Người Mẫu Mặc Thử Lên Form (Body Try-On)",
                script_text="Người mẫu bên em 1m75 nặng 68kg đang mặc size L cực kỳ tôn dáng và sang trọng ạ!",
                script_variants=(
                    "Người mẫu bên em 1m75 nặng 68kg đang mặc size L cực kỳ tôn dáng và sang trọng ạ!",
                    "Nhìn form mặc lên đẹp không cả nhà ơi! Size L cho người 65-80kg, tôn dáng cực đỉnh luôn ạ!",
                    "Xem thử lên người đi các bác! 1m75 - 68kg mặc size L vừa đẹp, không chật không rộng, form chuẩn lắm ạ!",
                ),
                duration_s=4.0,
                video_url="/assets/videos/2.mp4",
                broll_layout="FULL_SCREEN",
                obs_scene_name="SCENE_BROLL",
            ),
            TimelineSegment(
                segment_id="seg_4",
                title="4. Kêu Gọi Mua Hàng & Flash Sale (CTA)",
                script_text="Duy nhất hôm nay giảm 35%, chỉ còn 194k, các bác bấm ngay góc trái màn hình để đặt hàng nhé!",
                script_variants=(
                    "Duy nhất hôm nay giảm 35%, chỉ còn 194k, các bác bấm ngay góc trái màn hình để đặt hàng nhé!",
                    "Nhanh lên các bác ơi! Giảm 35% chỉ trong live này thôi, còn 194k thôi, bấm giỏ hàng góc trái ngay!",
                    "Ai chưa bấm giỏ hàng thì bấm ngay đi nha! Deal 35% giảm còn 194k này chỉ có hôm nay thôi đó ạ!",
                ),
                duration_s=3.5,
                video_url="/assets/videos/3.mp4",
                broll_layout="FULL_SCREEN",
                obs_scene_name="SCENE_MAIN",
            ),
        ]
        self.timeline_engine.set_segments(segments)

    async def sync_product_pin(
        self,
        product_id_or_name: str,
        payload: dict = None,
        operator_approved: bool = True,
    ) -> dict:
        """
        Synchronize product pinning from TikTok Platform or Dashboard Operator.
        Performs end-to-end alignment:
          1. Resolves/Enqueues target product in ProductQueueEngine.
          2. Pins and Activates product via Gateway under Policy Guard supervision.
          3. Generates 4-segment campaign script via CampaignGenerator.
          4. Hot-swaps TimelineEngine segments with tailored scripts & video assets.
          5. Updates legacy product engine and show state for global consistency.
        """
        import logging
        from autolive.domain.actions.action_types import ActionDomain, AudioPriority
        from autolive.domain.actions.action_request import ActionRequest

        logger = logging.getLogger(__name__)
        payload = payload or {}
        clean_id = product_id_or_name.strip()

        # Step 1: Find product in queue or create from payload
        target_prod = self.queue_engine.queue.get_product(clean_id)
        if not target_prod:
            # Search by name match
            for p in self.queue_engine.queue.products:
                if p.name.lower() == clean_id.lower() or clean_id.lower() in p.name.lower():
                    target_prod = p
                    break

        if not target_prod:
            # Create dynamic LiveProduct from webhook payload or defaults
            p_name = payload.get("product_name") or payload.get("name") or f"Sản Phẩm {clean_id}"
            p_price = float(payload.get("price") or payload.get("base_price_vnd") or 199000.0)
            p_thumb = payload.get("thumbnail_url") or "/assets/images/polo.jpg"
            p_discount = int(payload.get("discount_percent") or 30)

            target_prod = LiveProduct(
                product_id=clean_id,
                name=p_name,
                category=payload.get("category", "Thời Trang"),
                base_price_vnd=int(p_price),
                floor_price_vnd=int(p_price * 0.5),
                variants=[
                    DomainVariant(
                        sku_id=payload.get("sku_id") or f"{clean_id}_V1",
                        sku_code=f"{clean_id}-STD",
                        variant_name=p_name,
                        price_vnd=int(p_price),
                        discount_price_vnd=int(p_price * (100 - p_discount) / 100),
                        stock=int(payload.get("stock", 25)),
                        size="Tiêu chuẩn",
                        color="Mặc định",
                    )
                ],
                content=ProductContent(
                    thumbnail_url=p_thumb,
                ),
                script=ProductScript(
                    hook_script=payload.get("hook_script", ""),
                    feature_script=payload.get("feature_script", ""),
                    tryon_script=payload.get("tryon_script", ""),
                    fomo_cta_script=payload.get("fomo_cta_script", ""),
                ),
                lifecycle_state=ProductLifecycleState.READY,
                active_discount_percent=p_discount,
            )
            await self.queue_engine.enqueue_product(target_prod)

        # Step 2: Pin & Activate in Control Plane via Gateway
        act_pin = ActionRequest.create(
            action_type="PIN_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": target_prod.product_id, "operator_approved": operator_approved},
        )
        await self.gateway.submit_and_execute(act_pin)

        act_act = ActionRequest.create(
            action_type="ACTIVATE_PRODUCT",
            domain=ActionDomain.COMMERCE,
            priority=AudioPriority.CRITICAL_ORDER,
            payload={"product_id": target_prod.product_id, "operator_approved": operator_approved},
        )
        await self.gateway.submit_and_execute(act_act)

        # Step 3: Generate fresh 4-segment campaign script
        try:
            from autolive.engines.product_sequencer import ProductSequencer
            tone, persona = ProductSequencer._infer_tone_and_persona(target_prod)
            plan = self.campaign_generator.generate_campaign(
                product_name=target_prod.name,
                price=float(target_prod.base_price_vnd),
                discount_percent=int(target_prod.active_discount_percent or 30),
                tone=tone,
                persona=persona,
                key_features=target_prod.script.feature_script if target_prod.script else "",
                current_stock=target_prod.available_stock or target_prod.total_stock or 20,
            )

            # Step 4: Map into TimelineSegments with video/OBS mapping via Smart Product Vault Selector
            from autolive.integrations.tiktok.product_vault import ProductVaultManager
            vault_mgr = ProductVaultManager()
            smart_videos = vault_mgr.resolve_smart_segment_videos(target_prod.product_id)

            obs_map = {
                "HOOK": "SCENE_MAIN",
                "BODY_CLOSEUP": "SCENE_BROLL",
                "BODY_MODEL": "SCENE_BROLL",
                "CTA": "SCENE_MAIN",
            }
            new_segments = []
            for s in plan.segments:
                seg_script = s.script_vietnamese
                if target_prod.script:
                    custom_text = target_prod.script.get_segment_script(s.segment_index)
                    if custom_text and len(custom_text.strip()) > 0:
                        seg_script = custom_text

                # Resolve context video from Product Vault or campaign plan
                seg_video_url = s.video_url
                if s.segment_index in smart_videos and smart_videos[s.segment_index].get("video_url"):
                    seg_video_url = smart_videos[s.segment_index]["video_url"]

                if target_prod.content:
                    custom_vid = target_prod.content.get_segment_video_url(s.segment_index)
                    if custom_vid:
                        seg_video_url = custom_vid

                new_segments.append(
                    TimelineSegment(
                        segment_id=f"sync_{target_prod.product_id}_seg_{s.segment_index}",
                        title=s.title,
                        script_text=seg_script,
                        script_variants=tuple(s.script_variants) if s.script_variants else (),
                        duration_s=s.recommended_duration_s,
                        video_url=seg_video_url,
                        broll_layout=s.broll_layout,
                        obs_scene_name=obs_map.get(s.segment_type, "SCENE_MAIN"),
                    )
                )

            # Hot-swap live timeline
            self.timeline_engine.set_segments(new_segments)
            logger.info(
                f"[SystemContainer] ✅ Synced PIN for '{target_prod.name}' — "
                f"{len(new_segments)} timeline segments loaded."
            )
        except Exception as e:
            logger.warning(f"[SystemContainer] Campaign script generation fallback for '{target_prod.name}': {e}")

        # Step 5: Update Legacy Product Engine (Backward Compatibility)
        try:
            self.state = self.product_engine.set_active_product(target_prod.product_id, self.state)
        except Exception:
            pass

        return {
            "status": "success",
            "product_id": target_prod.product_id,
            "name": target_prod.name,
            "price_vnd": target_prod.current_selling_price_vnd,
            "stock": target_prod.available_stock,
            "message": f"Đã đồng bộ ghim sản phẩm '{target_prod.name}' lên S-Live!",
        }


# Global singleton
system = SystemContainer()

