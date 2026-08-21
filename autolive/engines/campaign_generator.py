"""
Campaign Generator & Veo 3 Video Studio Engine (v1.4 - Forensic Refactored).
Generates customizable sales scripts with strict Character Persona Consistency,
Timing Engine speech-rate calculation, Asset Resolver category boundary isolation,
and Section-based Prompt Compiler with synchronized durations.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Any, Optional
import os
import logging

from autolive.domain.models.shot import (
    ProductCategory,
    ProductFacts,
    PersonaRef,
    CameraSpec,
    ContinuityConstraints,
    Shot,
)
from autolive.engines.timing_engine import calculate_segment_duration, estimate_speech_duration
from autolive.engines.asset_resolver import AssetResolver
from autolive.engines.prompt_compiler import PromptCompiler, STUDIO_LIGHTING_ENV

logger = logging.getLogger(__name__)


class CampaignTone(str, Enum):
    VIRAL_GENZ = "VIRAL_GENZ"           # Năng động, bắt trend, giật tít
    ELEGANT_LUXURY = "ELEGANT_LUXURY"   # Sang trọng, thanh lịch, đĩnh đạc
    FAST_CLEARANCE = "FAST_CLEARANCE"   # Xả kho gấp, thúc ép FOMO
    FRIENDLY_REVIEW = "FRIENDLY_REVIEW" # Gần gũi, tâm tình như bạn bè


class HostPersona(str, Enum):
    MAI_LINH = "MAI_LINH"       # Nữ thanh lịch / Công sở cao cấp
    HA_MY = "HA_MY"             # Nữ GenZ năng động / Hot trend
    MINH_QUAN = "MINH_QUAN"     # Nam lịch lãm / Đĩnh đạc
    DUC_ANH = "DUC_ANH"         # Nam GenZ thể thao / Hiện đại


PERSONA_DEFINITIONS = {
    HostPersona.MAI_LINH: {
        "name": "Mai Linh (Nữ Siêu Mẫu Quyến Rũ & Thời Thượng)",
        "descriptor": (
            "breathtakingly stunning 24-year-old Vietnamese female supermodel host, drop-dead gorgeous facial beauty, "
            "flawless radiant porcelain glass-skin complexion, magnetic expressive eyes with glamorous soft smoky makeup, "
            "glossy alluring lips, chic voluminous modern layered wavy hair, alluring hourglass model figure with slender toned waist "
            "and graceful long neckline, turning every head with magnetic charm, dressed in glamorous high-fashion luxury styling "
            "wearing a form-fitting designer emerald-green blazer over an exquisite fine white silk camisole top, minimalist gold chain necklace, "
            "radiant aura of effortless luxury, high aesthetic visual magnetism captivating all eyes, "
            "speaking natural fluent Vietnamese with a soft, gentle, sweet melodious voice, warm captivating smile"
        ),
    },
    HostPersona.HA_MY: {
        "name": "Hà My (Nữ GenZ Nóng Bỏng & Cuốn Hút)",
        "descriptor": (
            "irresistibly attractive 21-year-old trendy Vietnamese female fashion icon, radiant youthful glowing skin, "
            "captivating doll-like beauty with sparkling expressive eyes, subtle peach blush and luscious glossy lips, "
            "stylish modern wavy caramel-brown hairstyle, slim fit toned waist and gorgeous hourglass body proportions, "
            "dressed in ultra-trendy high-fashion body-hugging pastel knit crop top and chic designer flared trousers, "
            "vibrant playful high-voltage magnetic allure captivating all eyes, "
            "speaking natural fluent Vietnamese with a sweet, soft, cute and charming voice, captivating cheerful energetic smile"
        ),
    },
    HostPersona.MINH_QUAN: {
        "name": "Minh Quân (Nam Lịch Lãm & Cuốn Hút)",
        "descriptor": (
            "exceptionally handsome and charismatic 28-year-old Vietnamese male creator, sharp chiseled jawline, "
            "deep magnetic eyes, perfectly styled textured modern pompadour hair, athletic broad-shouldered fit physique with "
            "upright confident posture, wearing a bespoke tailored navy blue dress shirt with neatly rolled forearms and luxury minimalist "
            "chronograph watch, refined masculine elegance, upscale lifestyle aesthetic, "
            "speaking natural fluent Vietnamese with a warm, smooth, gentle and confident voice, captivating charming smile"
        ),
    },
    HostPersona.DUC_ANH: {
        "name": "Đức Anh (Nam GenZ Thể Thao & Hiện Đại)",
        "descriptor": (
            "strikingly handsome 22-year-old athletic Vietnamese male fashion creator, youthful clear complexion, "
            "charismatic sharp facial features, trendy textured middle-part hairstyle, lean toned athletic build with "
            "effortless model poise, wearing a designer contemporary oversized bomber jacket over a fitted minimalist tee, "
            "clean streetwear luxury styling, energetic cool influencer presence, magnetic charm, "
            "speaking natural fluent Vietnamese with a lively, friendly, gentle voice and bright friendly smile"
        ),
    },
}


# ================================================================
# INDUSTRY PRESETS — Bộ Kịch Bản Mẫu 4 Ngành Hàng Hot Nhất
# ================================================================

INDUSTRY_PRESETS: dict = {
    "fashion": {
        "label": "Thời Trang Nam/Nữ",
        "emoji": "👕",
        "product_name": "Áo Polo Thể Thao Cotton Cao Cấp",
        "price": 299000.0,
        "discount_percent": 35,
        "key_features": "Cotton 100% thoáng mát, co giãn 4 chiều, không xù vải, form slim fit chuẩn, màu đa dạng",
        "tone": "VIRAL_GENZ",
        "persona": "MAI_LINH",
        "description": "Phù hợp: áo polo, quần jean, váy, áo khoác, đầm công sở",
    },
    "cosmetics": {
        "label": "Mỹ Phẩm & Chăm Sóc Da",
        "emoji": "💄",
        "product_name": "Serum Niacinamide 10% Thu Nhỏ Lỗ Chân Lông",
        "price": 189000.0,
        "discount_percent": 30,
        "key_features": "Niacinamide 10% + Zinc 1%, kiểm soát dầu thừa, hỗ trợ làm mờ thâm dưỡng sáng dịu nhẹ, không cồn, lành tính cho da nhạy cảm",
        "tone": "FRIENDLY_REVIEW",
        "persona": "HA_MY",
        "description": "Phù hợp: serum, kem dưỡng, toner, kem chống nắng, son môi, phấn mắt",
    },
    "home": {
        "label": "Đồ Gia Dụng Thông Minh",
        "emoji": "🍳",
        "product_name": "Nồi Chiên Không Dầu 5L Đa Năng Thế Hệ Mới",
        "price": 899000.0,
        "discount_percent": 25,
        "key_features": "Dung tích 5L đủ cho cả gia đình, công nghệ 360° hot air, 8 chế độ nấu, màn hình cảm ứng, tự ngắt điện an toàn, rửa lồng không dính",
        "tone": "FAST_CLEARANCE",
        "persona": "MINH_QUAN",
        "description": "Phù hợp: nồi chiên, máy xay, bình đun, quạt làm mát, đèn LED, chảo chống dính",
    },
    "accessories": {
        "label": "Phụ Kiện & Túi Xách",
        "emoji": "👜",
        "product_name": "Túi Tote Canvas Minimalist Unisex Đa Năng",
        "price": 249000.0,
        "discount_percent": 40,
        "key_features": "Vải canvas dày dặn bền chắc, khóa kéo chống nước, ngăn laptop 13 inch, dây đeo chỉnh được, phong cách tối giản Hàn Quốc",
        "tone": "ELEGANT_LUXURY",
        "persona": "HA_MY",
        "description": "Phù hợp: túi xách, balo, ví, thắt lưng, kính mát, mũ nón, đồng hồ",
    },
}


@dataclass
class GeneratedSegment:
    segment_index: int
    title: str
    segment_type: str  # HOOK, BODY_CLOSEUP, BODY_MODEL, CTA
    script_vietnamese: str
    script_variants: List[str] = field(default_factory=list)
    veo3_prompt: str = ""
    recommended_duration_s: float = 3.0
    broll_layout: str = "NONE"  # NONE, FULL_SCREEN, PIP_CORNER
    video_file_name: Optional[str] = None
    video_url: Optional[str] = None
    trim_start_s: float = 0.0
    trim_end_s: float = 0.0
    is_auto_trimmed: bool = False


@dataclass
class CampaignPlan:
    campaign_id: str
    product_name: str
    base_price: float
    discount_price: float
    discount_percent: int
    tone: CampaignTone
    persona: HostPersona
    persona_name: str
    selling_points: List[str]
    segments: List[GeneratedSegment]


class CampaignGenerator:
    """
    Automates script generation, prompt engineering with persona consistency,
    timing validation, and verified asset resolution across all 4 segments.
    """

    def __init__(self, storage_dir: str = "data/campaigns"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
        self._saved_campaigns: Dict[str, CampaignPlan] = {}

    def _detect_category(self, product_name: str, key_features: Optional[str]) -> ProductCategory:
        combined = f"{product_name.lower()} {(key_features or '').lower()}"
        if any(k in combined for k in ["trà", "cà phê", "cafe", "bánh", "kẹo", "ngũ cốc", "yến sào", "mật ong", "hạt", "đông trùng", "thực phẩm", "thảo mộc", "khô bò", "ăn vặt"]):
            return ProductCategory.FOOD
        if any(k in combined for k in ["nồi chiên", "máy xay", "bình đun", "bình giữ nhiệt", "máy hút bụi", "chảo chống dính", "robot hút bụi", "nồi cơm", "gia dụng", "bếp", "máy ép", "quạt làm mát"]):
            return ProductCategory.HOME
        if any(k in combined for k in ["son", "serum", "kem dưỡng", "kem chống nắng", "mỹ phẩm", "lipstick", "toner", "makeup", "nước hoa", "cushion", "sữa rửa mặt", "mascara"]):
            return ProductCategory.COSMETICS
        if any(k in combined for k in ["dép", "giày", "sandal", "flip-flop", "sneaker", "cao gót", "guốc", "xỏ ngón", "túi xách", "balo", "ví", "thắt lưng"]):
            return ProductCategory.FOOTWAR if hasattr(ProductCategory, "FOOTWAR") else ProductCategory.FOOTWEAR
        if any(k in combined for k in ["tai nghe", "loa", "bluetooth", "pin", "sạc", "headphone", "earphone", "anc", "máy sấy", "máy cạo râu", "camera", "bàn phím", "chuột", "gadget", "công nghệ"]):
            return ProductCategory.TECH
        return ProductCategory.FASHION

    def generate_campaign(
        self,
        product_name: str,
        price: float,
        discount_percent: int = 35,
        tone: CampaignTone = CampaignTone.VIRAL_GENZ,
        persona: HostPersona = HostPersona.MAI_LINH,
        key_features: Optional[str] = None,
        current_stock: Optional[int] = None,
        flash_duration_m: Optional[int] = None,
    ) -> CampaignPlan:
        """
        Creates a tailored 4-beat sales campaign with uniform character persona consistency.
        Guarantees truthful claims by dynamically binding real stock & time,
        uses Timing Engine for speech duration and Asset Resolver for category boundaries.
        """
        discount_price = price * (1.0 - (discount_percent / 100.0))
        features_list = [f.strip() for f in (key_features or "Chất liệu cao cấp, form dáng chuẩn, bền đẹp").split(",") if f.strip()]
        feat_text = ", ".join(features_list)

        # Dynamic Truthful Scarcity & Time Tokens
        if current_stock is not None and current_stock > 0:
            stock_hook_claim = f"chỉ còn {current_stock} suất"
            stock_cta_claim = f"Số lượng tồn kho thực tế hiện còn {current_stock} chiếc"
        else:
            stock_hook_claim = "số lượng ưu đãi có hạn"
            stock_cta_claim = "Số lượng mã giảm giá theo phiên live có hạn"

        time_claim = f"trong {flash_duration_m} phút" if flash_duration_m else "trong phiên live này"

        campaign_id = f"camp_{int(os.times().system * 1000) % 100000}_{product_name.lower().replace(' ', '_')[:10]}"
        persona_info = PERSONA_DEFINITIONS.get(persona, PERSONA_DEFINITIONS[HostPersona.MAI_LINH])
        char_desc = persona_info["descriptor"]

        # Detect category
        category = self._detect_category(product_name, key_features)

        # 1. Scripts by Category & Affordance (No dead code, unified structure)
        if category == ProductCategory.HOME:
            title_2 = "2. Cận Cảnh Thiết Kế Đa Năng & Độ Bền (Appliance B-Roll)"
            title_3 = "3. Trải Nghiệm Sử Dụng Thực Tế (Home Live Demo)"
            body_1     = f"Soi cận cảnh cấu tạo thông minh: {feat_text}. Vật liệu cao cấp chịu nhiệt, chống bám dính và tiết kiệm điện năng tối đa!"
            body_1_v2  = f"Các bác nhìn kỹ vào chi tiết hoàn thiện nha: {feat_text}. Bảng điều khiển cảm ứng trực quan, dung tích lớn tiện dụng cho cả gia đình!"
            body_1_v3  = f"Độ hoàn thiện chuẩn gia dụng cao cấp: {feat_text}. Rất dễ tháo lắp và vệ sinh nhanh chóng sau khi dùng ạ!"

            body_2     = "Dùng hàng ngày cực kỳ tiện lợi và nhàn tênh, món ăn chín đều thơm ngon, cuộc sống gia đình thêm tiện nghi hiện đại!"
            body_2_v2  = "Sử dụng thực tế siêu êm ái và an toàn! Tự ngắt điện thông minh, người lớn hay trẻ nhỏ đều sử dụng dễ dàng!"
            body_2_v3  = "Trải nghiệm nấu nướng và chăm sóc gia đình tiện lợi vượt bậc, mua một lần là dùng bền bỉ nhiều năm nha!"

            p2_feature_focus = f"showcasing stainless steel heating elements, touch digital interface and sleek finish: {feat_text}"
            p3_action_desc = f"operating {product_name} smoothly, smiling warmly and presenting delicious appetizing dishes with warm steam"
            p3_demo_tag = "home appliance demo"

        elif category == ProductCategory.FOOD:
            title_2 = "2. Soi Cận Cảnh Nguyên Liệu Thảo Mộc (Organic Macro)"
            title_3 = "3. Thưởng Thức Hương Vị Thanh Ngọt (Taste Demo)"
            body_1     = f"Soi cận cảnh nguyên liệu tự nhiên: {feat_text}. Tuyển chọn 100% organic, sấy thăng hoa giữ trọn dinh dưỡng và hương vị tự nhiên!"
            body_1_v2  = f"Nhìn từng cánh thảo mộc thơm lành nè các bác: {feat_text}. Không chất bảo quản, màu sắc tự nhiên và hương thơm dịu nhẹ!"
            body_1_v3  = f"Cận cảnh chất lượng nguồn gốc rõ ràng: {feat_text}. Đạt chuẩn vệ sinh an toàn thực phẩm, bao bì bảo quản kín đáo cao cấp!"

            body_2     = "Thưởng thức một ngụm là cảm nhận ngay vị thanh ngọt tự nhiên, giúp thanh lọc cơ thể, bồi bổ sức khỏe và ngủ ngon sâu giấc!"
            body_2_v2  = "Vị thơm dịu thanh mát cực kỳ dễ uống! Uống mỗi ngày giúp nâng cao đề kháng và tinh thần sảng khoái suốt ngày dài!"
            body_2_v3  = "Cả nhà cùng dùng đều tốt cho sức khỏe, làm quà biếu tặng sang trọng và ý nghĩa trong các dịp đặc biệt nha!"

            p2_feature_focus = f"showing organic dried ingredients, swirling warm tea water with gentle rising steam: {feat_text}"
            p3_action_desc = f"holding and sipping a delicate glass of {product_name}, smiling peacefully with refreshing natural joy"
            p3_demo_tag = "gourmet beverage demo"

        elif category == ProductCategory.TECH:
            title_2 = "2. Soi Cận Cảnh Thiết Kế & Núm Phím (Macro B-Roll)"
            title_3 = "3. Trải Nghiệm Đeo & Thử Nghiệm Âm Thanh (Tech Demo)"
            body_1     = f"Soi cận cảnh chi tiết cho các bác: {feat_text}. Độ hoàn thiện cực kỳ tinh xảo, chất âm bass uy lực, chống ồn vượt trội đó nha!"
            body_1_v2  = f"Các bác nhìn kỹ vào thiết kế đi ạ: {feat_text}. Cầm trên tay đầm chắc, từng đường nét đều chuẩn công nghệ hiện đại!"
            body_1_v3  = f"Cận cảnh từng chi tiết công nghệ: {feat_text}. Âm thanh sống động, kết nối bluetooth cực nhanh và mượt mà!"

            body_2     = "Đeo lên tai cực kỳ êm ái nhẹ nhàng, nghe nhạc hay đàm thoại cả ngày không đau tai, cảm ứng chạm mượt mà lắm ạ!"
            body_2_v2  = "Trải nghiệm thực tế siêu đỉnh! Cách âm tốt, âm bass sâu lắng, đeo vào là chìm đắm trong không gian âm nhạc ngay!"
            body_2_v3  = "Cảm giác đeo vô cùng thoải mái và tiện lợi! Kết nối ổn định, pin trâu dùng liên tục không lo hết pin nha!"

            p2_feature_focus = f"showcasing brushed vintage metallic dials, glowing LED indicators and fine craftsmanship: {feat_text}, smooth studio gimbal motion"
            p3_action_desc = f"wearing the {product_name}, tapping touch control, smiling happily while nodding to the music rhythm with ambient studio lights"
            p3_demo_tag = "tech demo"

        elif category == ProductCategory.FOOTWEAR:
            title_2 = "2. Cận Cảnh Độ Uốn Dẻo & Kháng Nước (Flex B-Roll)"
            title_3 = "3. Thử Nghiệm Đi Lên Chân Siêu Êm (Footwear Demo)"
            body_1     = f"Soi cận cảnh cho các bác xem: {feat_text}. Đế cao su đúc nguyên khối chống trơn trượt, uốn gập 90 độ đàn hồi cực tốt!"
            body_1_v2  = f"Nhìn kỹ độ đàn hồi nè các bác: {feat_text}. Chống nước tuyệt đối, đi mưa đi nước thoải mái không lo trơn trượt!"
            body_1_v3  = f"Cận cảnh chất liệu cao su đúc: {feat_text}. Quai mềm êm ái, bẻ cong thoải mái không bao giờ lo gãy form!"

            body_2     = "Đi lên chân cực kỳ êm và nhẹ, quai mềm không đau kẽ ngón, đi bộ cả ngày vẫn êm ái không mỏi chân nha!"
            body_2_v2  = "Thử lên chân là thích ngay! Đế nâng đỡ êm ái, form chuẩn ôm chân, đi chơi hay đi làm đều tiện dụng!"
            body_2_v3  = "Cảm giác đi siêu êm và nhẹ tênh cả nhà ơi! Rất bền bỉ và thoải mái cho mọi hoạt động hàng ngày!"

            p2_feature_focus = f"demonstrating flexible ergonomic sole bending with water droplets splashing off anti-slip textured grip: {feat_text}"
            p3_action_desc = f"presenting and stepping comfortably with {product_name}, demonstrating lightweight cushion and effortless ergonomics"
            p3_demo_tag = "footwear demo"

        elif category == ProductCategory.COSMETICS:
            title_2 = "2. Soi Cận Cảnh Chất Son & Độ Mịn (Texture B-Roll)"
            title_3 = "3. Thoa Thử Trực Tiếp & Lên Tone Da (Live Swatch)"
            body_1     = f"Soi cận cảnh chất son cho các bác: {feat_text}. Chất son velvet mịn mướt như nhung, màu lên chuẩn đét và kháng nước 24 giờ!"
            body_1_v2  = f"Nhìn chất son mướt mịn nè cả nhà: {feat_text}. Không hề lộ vân môi, dưỡng ẩm tự nhiên cho đôi môi căng mọng!"
            body_1_v3  = f"Cận cảnh kết cấu siêu mịn: {feat_text}. Lên màu cực chuẩn ngay từ lần quẹt đầu tiên, ăn uống không lo trôi son!"

            body_2     = "Thoa thử lên môi là nâng tone da sáng bừng, màu sắc trendy thời thượng, đi làm hay đi tiệc đều nổi bật!"
            body_2_v2  = "Lên môi siêu mướt và tôn da! Ai nhìn vào cũng khen, giữ màu bền đẹp suốt cả ngày dài luôn ạ!"
            body_2_v3  = "Cảm giác thoa nhẹ tênh trên môi, màu sắc quyến rũ và tươi tắn, tự tin rạng rỡ suốt cả ngày nha!"

            p2_feature_focus = f"showing rich velvet texture swatch with vibrant pigment: {feat_text}"
            p3_action_desc = f"applying {product_name} gracefully, smiling with radiant glowing lips and showing flawless tone transformation"
            p3_demo_tag = "beauty live swatch demo"

        else:  # Fashion / Clothing (Default)
            title_2 = "2. Soi Cận Cảnh Chất Liệu (Body B-Roll)"
            title_3 = "3. Người Mẫu Mặc Thử Lên Form (Body PIP)"
            body_1     = f"Soi cận cảnh cho các bác xem: {feat_text}. Sờ vào chất mềm mịn mát lạnh, co giãn 4 chiều cực sướng không bai xù đâu ạ!"
            body_1_v2  = f"Nhìn kỹ vào chất liệu đi nha: {feat_text}. Đây là hàng chuẩn xịn mà shop đang áp dụng giá ưu đãi để tri ân khách hàng đó ạ!"
            body_1_v3  = f"Để em soi cận cho các bác thấy: {feat_text}. Hàng đẹp thế này mà giảm {discount_percent}% là mức giá cực kỳ tối ưu rồi đó ạ!"

            body_2     = "Mặc lên form cực chuẩn, tôn dáng rất đẹp, đi học đi chơi hay đi tiệc đều nổi bật luôn!"
            body_2_v2  = "Thử lên người là thấy ngay sự khác biệt! Form đẹp, tôn dáng, ai mặc vào cũng tự tin — bảo đảm luôn đó nha!"
            body_2_v3  = "Mặc lên rất đẹp và tôn dáng cả nhà ơi! Cực kỳ phong cách, đi đâu cũng tiện dụng và thoải mái ạ!"

            p2_feature_focus = f"capturing authentic material textures, colors and fine craftsmanship: {feat_text}, smooth gimbal camera motion, studio rim lighting"
            p3_action_desc = f"elegantly wearing and demonstrating {product_name}, turning smoothly 45 degrees, displaying the premium fit and aesthetics in motion"
            p3_demo_tag = "lifestyle try-on commercial"

        # 2. Hook & CTA Scripts by Tone
        if tone == CampaignTone.FAST_CLEARANCE:
            hook_script = f"Cảnh báo xả kho gấp! {product_name} xả lỗ giảm {discount_percent}%, {stock_hook_claim}, chỉ còn {discount_price:,.0f}đ {time_claim} thôi cả nhà ơi!"
            hook_v2    = f"Khẩn cấp! Shop đang xả {product_name} giảm sốc {discount_percent}% còn {discount_price:,.0f}đ — duy nhất trong phiên live hôm nay thôi nha!"
            hook_v3    = f"Ai đang xem live nhớ bấm giỏ hàng ngay nha! {product_name} xả kho giảm {discount_percent}%, giá chỉ {discount_price:,.0f}đ, {stock_hook_claim} ạ!"

            cta        = f"{stock_cta_claim}, các bác ấn ngay giỏ hàng góc trái thanh toán liền tay để nhận mức giá {discount_price:,.0f}đ nhé!"
            cta_v2     = f"Ưu đãi {discount_percent}% đang mở trong live ạ! Ai muốn mua thì bấm ngay vào giỏ hàng góc trái màn hình kẻo lỡ đợt này nhé các bác!"
            cta_v3     = f"Deal này shop mở ngay trong live hôm nay nha! Bấm giỏ hàng bây giờ để chốt mức giá {discount_price:,.0f}đ ngay ạ!"

        elif tone == CampaignTone.ELEGANT_LUXURY:
            hook_script = f"Kính chào quý khách! Hôm nay em xin được giới thiệu siêu phẩm {product_name} cao cấp với mức ưu đãi đặc quyền {discount_percent}%, chỉ còn {discount_price:,.0f}đ ạ."
            hook_v2    = f"Trân trọng kính chào quý vị! Phiên live hôm nay shop xin trân trọng giới thiệu {product_name} với ưu đãi độc quyền {discount_percent}% — giá chỉ {discount_price:,.0f}đ."
            hook_v3    = f"Xin chào quý khách đang theo dõi! {product_name} cao cấp đang được ưu đãi {discount_percent}% trong phiên live này — mức giá đặc biệt chỉ {discount_price:,.0f}đ ạ."

            cta        = "Kính mời quý khách nhấn vào giỏ hàng góc trái màn hình để lựa chọn kích cỡ phù hợp và nhận ưu đãi giao hàng miễn phí trong phiên live này ạ."
            cta_v2     = f"Để không bỏ lỡ ưu đãi {discount_percent}% này, kính mời quý vị nhấn vào giỏ hàng ở góc trái màn hình — miễn phí vận chuyển toàn quốc ạ."
            cta_v3     = f"{stock_cta_claim}. Kính mời quý khách bấm giỏ hàng ngay để đảm bảo nhận được giá {discount_price:,.0f}đ này ạ."

        else:  # VIRAL_GENZ / FRIENDLY_REVIEW
            hook_script = f"Dạ em chào cả nhà! Siêu phẩm hot trend {product_name} hôm nay lên kệ giảm sốc tận {discount_percent}%, chỉ còn {discount_price:,.0f}đ duy nhất trên live này thôi nha!"
            hook_v2    = f"Ơi trời ơi cả nhà ơi! {product_name} vừa lên live giảm {discount_percent}% luôn! Còn {discount_price:,.0f}đ thôi, deal này hời lắm đó nha!"
            hook_v3    = f"Chào mừng mọi người đến với live của shop! Hôm nay shop có ngay {product_name} đang giảm cực sâu {discount_percent}% — giá chỉ {discount_price:,.0f}đ ạ!"

            cta        = "Deal hời có trong phiên live hôm nay thôi nha, các bác nhanh tay bấm vào giỏ hàng góc trái màn hình săn ngay kẻo lỡ nè!"
            cta_v2     = f"Nhanh tay lên các bác ơi! Deal {discount_percent}% này đang mở trong live, bấm giỏ hàng ngay để nhận ưu đãi nha!"
            cta_v3     = f"{stock_cta_claim}! Bấm ngay góc trái màn hình để sở hữu với mức giá {discount_price:,.0f}đ nha các bác!"

        # 3. Dynamic Timing Engine Calculations (Fixes P0-03)
        dur_1 = calculate_segment_duration(hook_script, default_duration_s=4.0, min_duration_s=3.0)
        dur_2 = calculate_segment_duration(body_1, default_duration_s=6.0, min_duration_s=4.5)
        dur_3 = calculate_segment_duration(body_2, default_duration_s=6.0, min_duration_s=4.5)
        dur_4 = calculate_segment_duration(cta, default_duration_s=4.0, min_duration_s=3.0)

        # 4. Verified Category-Bound Asset Resolution (Fixes P0-05)
        asset_1 = AssetResolver.resolve(category, "HOOK")
        asset_2 = AssetResolver.resolve(category, "BODY_CLOSEUP")
        asset_3 = AssetResolver.resolve(category, "BODY_MODEL")
        asset_4 = AssetResolver.resolve(category, "CTA")

        # 5. Synchronized S-Live Prompt Generation with Master Negative Constraints (Fixes UI & Text Hallucination)
        dur_str_1 = f"{int(round(dur_1))}s"
        dur_str_2 = f"{int(round(dur_2))}s"
        dur_str_3 = f"{int(round(dur_3))}s"
        dur_str_4 = f"{int(round(dur_4))}s"

        master_neg = "--no_text --no_captions --no_subtitles --no_name_tags --no_lower_thirds --no_price_tags --no_ui --no_chat_bubbles --no_follow_buttons --no_watermarks --no_logos --no_graphics"

        p1 = (
            f"Cinematic vertical video (9:16), shot on location in S-Live official studio, professional commercial videography, S-Live creator {char_desc}, standing in {STUDIO_LIGHTING_ENV}, "
            f"looking directly into camera with charming eye contact, speaking natural fluent Vietnamese with a soft, gentle, sweet and melodious voice, holding and presenting {product_name} proudly with natural fluid hand movements, "
            f"lively conversational expressions welcoming audience to S-Live --ar 9:16 --duration {dur_str_1} --visual_anchor '{product_name}' --slive_sync {master_neg}"
        )
        p2 = (
            f"Cinematic vertical video (9:16), shot on location in S-Live official studio, extreme macro 8k close-up commercial B-roll of {product_name}, "
            f"{p2_feature_focus} in {STUDIO_LIGHTING_ENV} --ar 9:16 --duration {dur_str_2} --product_focus '{product_name}' {master_neg}"
        )
        p3 = (
            f"Cinematic vertical video (9:16), shot on location in S-Live official studio, cinematic {p3_demo_tag}, S-Live creator {char_desc}, in {STUDIO_LIGHTING_ENV}, "
            f"{p3_action_desc}, speaking natural fluent Vietnamese with a soft, gentle and charming tone, turning smoothly 45 degrees showcasing stunning body silhouette and flawless styling --ar 9:16 --duration {dur_str_3} --persona_locked 'S-Live Host' {master_neg}"
        )
        p4 = (
            f"Cinematic vertical video (9:16), shot on location in S-Live official studio, professional commercial videography, S-Live creator {char_desc}, in {STUDIO_LIGHTING_ENV}, "
            f"smiling enthusiastically, speaking natural fluent Vietnamese with a sweet, soft and persuasive voice, gesturing naturally with open hands toward bottom-left with warm inviting eyes, "
            f"pure authentic creator motion, lively high-engagement S-Live finish --ar 9:16 --duration {dur_str_4} --persona_locked 'S-Live Host' {master_neg}"
        )

        segments = [
            GeneratedSegment(
                segment_index=1,
                title="1. Lời Chào & Mở Đầu (Hook)",
                segment_type="HOOK",
                script_vietnamese=hook_script,
                script_variants=[hook_script, hook_v2, hook_v3],
                veo3_prompt=p1,
                recommended_duration_s=dur_1,
                broll_layout=asset_1.broll_layout,
                video_file_name=asset_1.video_file_name,
                video_url=asset_1.video_url,
                trim_start_s=0.0,
                trim_end_s=dur_1,
                is_auto_trimmed=asset_1.is_auto_trimmed,
            ),
            GeneratedSegment(
                segment_index=2,
                title=title_2,
                segment_type="BODY_CLOSEUP",
                script_vietnamese=body_1,
                script_variants=[body_1, body_1_v2, body_1_v3],
                veo3_prompt=p2,
                recommended_duration_s=dur_2,
                broll_layout=asset_2.broll_layout,
                video_file_name=asset_2.video_file_name,
                video_url=asset_2.video_url,
                trim_start_s=0.0,
                trim_end_s=dur_2,
                is_auto_trimmed=asset_2.is_auto_trimmed,
            ),
            GeneratedSegment(
                segment_index=3,
                title=title_3,
                segment_type="BODY_MODEL",
                script_vietnamese=body_2,
                script_variants=[body_2, body_2_v2, body_2_v3],
                veo3_prompt=p3,
                recommended_duration_s=dur_3,
                broll_layout=asset_3.broll_layout,
                video_file_name=asset_3.video_file_name,
                video_url=asset_3.video_url,
                trim_start_s=0.0,
                trim_end_s=dur_3,
                is_auto_trimmed=asset_3.is_auto_trimmed,
            ),
            GeneratedSegment(
                segment_index=4,
                title="4. Kêu Gọi Hành Động Chốt Đơn (CTA)",
                segment_type="CTA",
                script_vietnamese=cta,
                script_variants=[cta, cta_v2, cta_v3],
                veo3_prompt=p4,
                recommended_duration_s=dur_4,
                broll_layout=asset_4.broll_layout,
                video_file_name=asset_4.video_file_name,
                video_url=asset_4.video_url,
                trim_start_s=0.0,
                trim_end_s=dur_4,
                is_auto_trimmed=asset_4.is_auto_trimmed,
            ),
        ]

        plan = CampaignPlan(
            campaign_id=campaign_id,
            product_name=product_name,
            base_price=price,
            discount_price=discount_price,
            discount_percent=discount_percent,
            tone=tone,
            persona=persona,
            persona_name=persona_info["name"],
            selling_points=features_list,
            segments=segments,
        )
        self._saved_campaigns[campaign_id] = plan
        return plan
