"""
Examine the exact product rows in media_1786894406662.png
"""
from PIL import Image
import os

upload_dir = r"C:\Users\quanying_zhang\.gemini\antigravity\brain\102ea5c3-c0c2-497c-9460-7cfe447f80a7\.user_uploaded"
target_dir = r"d:\SCMD_Tech\15.scmd-auto-live\ui\assets\images"

img1 = Image.open(os.path.join(upload_dir, "media_1786894406662.png")).convert("RGB")
img2 = Image.open(os.path.join(upload_dir, "media_1786894586205.png")).convert("RGB")

# Let's crop full row 1, 2, 3 from img1 (from x=50 to x=350)
row1 = img1.crop((60, 220, 360, 290))
row1.save(os.path.join(target_dir, "row1.png"))

row2 = img1.crop((60, 290, 360, 360))
row2.save(os.path.join(target_dir, "row2.png"))

row3 = img1.crop((60, 360, 360, 430))
row3.save(os.path.join(target_dir, "row3.png"))

# In img2:
row4 = img2.crop((60, 220, 360, 290))
row4.save(os.path.join(target_dir, "row4.png"))

# Now let's crop just the square thumbnail icons (x=68..128)
thumb1 = img1.crop((68, 230, 118, 280)).resize((300, 300), Image.Resampling.LANCZOS)
thumb1.save(os.path.join(target_dir, "polo.jpg"), "JPEG", quality=95)

thumb2 = img1.crop((68, 300, 118, 350)).resize((300, 300), Image.Resampling.LANCZOS)
thumb2.save(os.path.join(target_dir, "dep.jpg"), "JPEG", quality=95)

thumb3 = img1.crop((68, 370, 118, 420)).resize((300, 300), Image.Resampling.LANCZOS)
thumb3.save(os.path.join(target_dir, "short.jpg"), "JPEG", quality=95)

thumb4 = img2.crop((68, 230, 118, 280)).resize((300, 300), Image.Resampling.LANCZOS)
thumb4.save(os.path.join(target_dir, "headphone.jpg"), "JPEG", quality=95)

print("Extracted exact real product thumbnails from user's TikTok Shop dashboard!")
