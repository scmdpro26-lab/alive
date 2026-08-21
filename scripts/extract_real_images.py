"""
Finds and crops the 4 real product images from the TikTok shop screenshots.
"""
from PIL import Image
import os

upload_dir = r"C:\Users\quanying_zhang\.gemini\antigravity\brain\102ea5c3-c0c2-497c-9460-7cfe447f80a7\.user_uploaded"
target_dir = r"d:\SCMD_Tech\15.scmd-auto-live\ui\assets\images"
os.makedirs(target_dir, exist_ok=True)

img1 = Image.open(os.path.join(upload_dir, "media_1786894406662.png")).convert("RGB")
img2 = Image.open(os.path.join(upload_dir, "media_1786894586205.png")).convert("RGB")

# Let's inspect rows in img1:
# The table header is around y=160-200.
# Row 1 (Áo Polo): x=60..130, y=200..260
# Row 2 (Dép Kẹp): x=60..130, y=270..330
# Row 3 (Quần Short): x=60..130, y=340..400
# Row 4 (X12 Tai Nghe): in img2 around y=200..270

# Let's crop precise squares:
# In media_1786894406662.png:
# Let's crop multiple patches to find exact thumbnails
for y in range(180, 480, 50):
    crop = img1.crop((60, y, 125, y + 55))
    crop.save(os.path.join(target_dir, f"crop_img1_y{y}.png"))

for y in range(180, 480, 50):
    crop = img2.crop((60, y, 125, y + 55))
    crop.save(os.path.join(target_dir, f"crop_img2_y{y}.png"))

print("Test crops saved as PNG!")
