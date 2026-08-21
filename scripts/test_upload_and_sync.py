import urllib.request
import json
import base64
import re
import os

# 1. Scrape session token
html = urllib.request.urlopen("http://127.0.0.1:8000/studio.html").read().decode("utf-8")
m = re.search(r'__SCMD_AUTH_TOKEN__\s*=\s*"([^"]+)"', html)
token = m.group(1)

# 2. Read sample video file as base64
sample_path = "ui/assets/videos/video1.mp4"
with open(sample_path, "rb") as f:
    vid_bytes = f.read()
b64_str = "data:video/mp4;base64," + base64.b64encode(vid_bytes).decode("utf-8")

# 3. Upload to server vault
upload_req = urllib.request.Request(
    "http://127.0.0.1:8000/api/tiktok/products/vault/upload_video",
    data=json.dumps({
        "product_id": "SKU_CUSTOM_TEST",
        "video_base64": b64_str,
        "filename": "seg_1_custom.mp4",
        "segment_tag": "hook"
    }).encode("utf-8"),
    headers={"Content-Type": "application/json", "X-SCMD-Token": token}
)
upload_res = json.loads(urllib.request.urlopen(upload_req).read().decode("utf-8"))
print("UPLOAD RESULT:", upload_res)
assert upload_res["video_url"].startswith("/api/vault/video/"), "Invalid video URL"

# 4. Sync product with this uploaded URL
sync_req = urllib.request.Request(
    "http://127.0.0.1:8000/api/timeline/multi_product_sync",
    data=json.dumps({
        "products": [{
            "product_id": "SKU_CUSTOM_TEST",
            "name": "Sản Phẩm Test Video Mới",
            "price": 350000,
            "discount_percent": 20,
            "segments": [
                {
                    "segment_index": 1,
                    "title": "1. Hook Video Tải Lên",
                    "script_text": "Chào mừng cả nhà đến với video custom mới nhất!",
                    "duration_s": 4.0,
                    "video_url": upload_res["video_url"],
                    "broll_layout": "FULL_SCREEN"
                }
            ]
        }],
        "active_product_id": "SKU_CUSTOM_TEST"
    }).encode("utf-8"),
    headers={"Content-Type": "application/json", "X-SCMD-Token": token}
)
sync_res = json.loads(urllib.request.urlopen(sync_req).read().decode("utf-8"))
print("SYNC RESULT:", sync_res)

# 5. Fetch state
state_req = urllib.request.Request(
    "http://127.0.0.1:8000/api/state",
    headers={"X-SCMD-Token": token}
)
state_res = json.loads(urllib.request.urlopen(state_req).read().decode("utf-8"))
print("\n--- NEW LIVE STATE ---")
print("Product:", state_res.get("product_name"))
print("Active Video URL:", state_res.get("current_segment_video_url"))
print("Layout:", state_res.get("current_segment_broll_layout"))
assert state_res.get("current_segment_video_url") == upload_res["video_url"]
print("\n>>> ALL TESTS PASSED SUCCESSFULLY! <<<")
