"""
Inspects user uploaded screenshots to locate and crop the 4 real product images from TikTok Shop dashboard.
"""
from PIL import Image
import os

upload_dir = r"C:\Users\quanying_zhang\.gemini\antigravity\brain\102ea5c3-c0c2-497c-9460-7cfe447f80a7\.user_uploaded"
files = os.listdir(upload_dir)
for f in files:
    p = os.path.join(upload_dir, f)
    try:
        im = Image.open(p)
        print(f"{f}: size={im.size}, mode={im.mode}")
    except Exception as e:
        print(f"Error {f}: {e}")
