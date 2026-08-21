"""
Inspect and crop pixel-perfect product image squares from TikTok Live product table.
"""
from PIL import Image
import os

upload_dir = r"C:\Users\quanying_zhang\.gemini\antigravity\brain\102ea5c3-c0c2-497c-9460-7cfe447f80a7\.user_uploaded"
target_dir = r"d:\SCMD_Tech\15.scmd-auto-live\ui\assets\images"

img1 = Image.open(os.path.join(upload_dir, "media_1786894406662.png")).convert("RGB")
img2 = Image.open(os.path.join(upload_dir, "media_1786894586205.png")).convert("RGB")

# Let's save a slice of x=0..200, y=150..550 with grid marks
annotated = img1.copy()
# Save cropped rows to see where the product thumbnails are located
# Row 1 (Áo Polo):
# Row 2 (Dép Kẹp):
# Row 3 (Combo 3 Quần Short):
# Row 4 (X12 Tai Nghe in img2):

# Let's crop wider area around each row to get the exact square image
crop_p1 = img1.crop((70, 235, 115, 280))
crop_p1.save(os.path.join(target_dir, "polo_raw.png"))

crop_p2 = img1.crop((70, 305, 115, 350))
crop_p2.save(os.path.join(target_dir, "dep_raw.png"))

crop_p3 = img1.crop((70, 375, 115, 420))
crop_p3.save(os.path.join(target_dir, "short_raw.png"))

crop_p4 = img2.crop((70, 235, 115, 280))
crop_p4.save(os.path.join(target_dir, "headphone_raw.png"))

# Save directly as polo.jpg, dep.jpg, short.jpg, headphone.jpg
crop_p1.resize((300, 300), Image.Resampling.LANCZOS).save(os.path.join(target_dir, "polo.jpg"), "JPEG", quality=100)
crop_p2.resize((300, 300), Image.Resampling.LANCZOS).save(os.path.join(target_dir, "dep.jpg"), "JPEG", quality=100)
crop_p3.resize((300, 300), Image.Resampling.LANCZOS).save(os.path.join(target_dir, "short.jpg"), "JPEG", quality=100)
crop_p4.resize((300, 300), Image.Resampling.LANCZOS).save(os.path.join(target_dir, "headphone.jpg"), "JPEG", quality=100)

print("Exact product images from TikTok Shop showcase cropped and saved!")
