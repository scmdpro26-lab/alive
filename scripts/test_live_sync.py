"""
Verification of live state and sync between Studio, Dashboard, and OBS Overlay.
"""
import urllib.request
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

# 1. Fetch token from studio.html
html = urllib.request.urlopen("http://127.0.0.1:8000/studio.html").read().decode("utf-8")
token = re.search(r'__SCMD_AUTH_TOKEN__\s*=\s*"([^"]+)"', html).group(1)

# 2. Multi product timeline sync
payload = {
    "products": [
        {
            "product_id": "SKU_POLO_01",
            "name": "Áo Polo Thể Thao Nam Cao Cấp Co Giãn 4 Chiều",
            "price": 299999,
            "discount_percent": 53,
            "segments": [
                {
                    "segment_index": 1,
                    "title": "1. Lời Chào & Mở Đầu (Hook)",
                    "script_text": "Dạ em chào cả nhà yêu! Áo polo thể thao co giãn 4 chiều hôm nay giảm sốc 53%!",
                    "video_url": "/assets/videos/video1.mp4",
                    "broll_layout": "FULL_SCREEN"
                },
                {
                    "segment_index": 2,
                    "title": "2. Soi Cận Cảnh Chất Liệu (Body B-Roll)",
                    "script_text": "Soi cận cảnh chất vải cá sấu co giãn 4 chiều mềm mịn mát lạnh!",
                    "video_url": "/assets/videos/1.mp4",
                    "broll_layout": "FULL_SCREEN"
                }
            ]
        }
    ],
    "active_product_id": "SKU_POLO_01"
}

req = urllib.request.Request(
    "http://127.0.0.1:8000/api/timeline/multi_product_sync",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json", "X-SCMD-Token": token}
)

res = json.loads(urllib.request.urlopen(req).read().decode("utf-8"))
print("SYNC RESPONSE:", res)

# 3. Query state from overlay / browser point-of-view (With session token)
state_req = urllib.request.Request(
    f"http://127.0.0.1:8000/api/state?token={token}"
)
state = json.loads(urllib.request.urlopen(state_req).read().decode("utf-8"))
print("\n--- OVERLAY SHOW STATE ---")
print("Product Name:", state.get("product_name"))
print("Current Script:", state.get("current_segment_script"))
print("Current Video:", state.get("current_segment_video_url"))
print("B-Roll Layout:", state.get("current_segment_broll_layout"))
