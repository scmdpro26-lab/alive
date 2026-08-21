"""
Generates crisp, branded product thumbnail images in ui/assets/images/ for TikTok Shop Showcase products.
"""
import os
from PIL import Image, ImageDraw, ImageFont

img_dir = "ui/assets/images"
os.makedirs(img_dir, exist_ok=True)

products = [
    {
        "filename": "polo.jpg",
        "bg": (26, 43, 76),
        "accent": (56, 189, 248),
        "title": "ÁO POLO SPORT",
        "badge": "GIẢM 53%",
        "sub": "Vải Cá Sấu Cotton"
    },
    {
        "filename": "dep.jpg",
        "bg": (19, 78, 74),
        "accent": (52, 211, 153),
        "title": "DÉP XỎ NGÓN",
        "badge": "GIẢM 38%",
        "sub": "Đế Cao Su Đúc Êm"
    },
    {
        "filename": "short.jpg",
        "bg": (51, 65, 85),
        "accent": (244, 114, 182),
        "title": "QUẦN SHORT TÂY",
        "badge": "COMBO 3 CÁI",
        "sub": "Tuyết Mưa Co Giãn"
    },
    {
        "filename": "headphone.jpg",
        "bg": (120, 53, 15),
        "accent": (251, 191, 36),
        "title": "TAI NGHE RETRO X12",
        "badge": "TẶNG 3 QUÀ",
        "sub": "Vintage Bluetooth 5.3"
    },
]

for p in products:
    im = Image.new("RGB", (400, 400), p["bg"])
    draw = ImageDraw.Draw(im)

    # Gradient border
    draw.rectangle([10, 10, 390, 390], outline=p["accent"], width=6)
    draw.rectangle([20, 20, 380, 380], outline=(255, 255, 255, 60), width=2)

    # Accent badge box
    draw.rounded_rectangle([40, 40, 360, 100], radius=15, fill=p["accent"])
    draw.text((60, 52), p["badge"], fill=(15, 23, 42), font_size=32)

    # Center Title
    draw.text((40, 160), p["title"], fill=(255, 255, 255), font_size=30)

    # Subtitle
    draw.text((40, 230), p["sub"], fill=p["accent"], font_size=24)

    # SCMD Certified Live Commerce Stamp
    draw.rounded_rectangle([40, 310, 360, 360], radius=10, fill=(15, 23, 42))
    draw.text((65, 323), "TIKTOK LIVE · SCMD AUTHENTIC", fill=(203, 213, 225), font_size=18)

    save_path = os.path.join(img_dir, p["filename"])
    im.save(save_path, "JPEG", quality=95)
    print(f"Generated {save_path}")

print("All 4 product thumbnails generated successfully!")
