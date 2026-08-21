import urllib.request
import json
import re

# 1. Fetch token from studio.html
html = urllib.request.urlopen("http://127.0.0.1:8000/studio.html").read().decode("utf-8")
m = re.search(r'__SCMD_AUTH_TOKEN__\s*=\s*"([^"]+)"', html)
assert m, "Token not found in studio.html"
token = m.group(1)
print(f"Verified Session Token: {token}")

# 2. Test POST /api/obs/auto_setup
obs_req = urllib.request.Request(
    "http://127.0.0.1:8000/api/obs/auto_setup",
    data=b"{}",
    headers={"Content-Type": "application/json", "X-SCMD-Token": token}
)
obs_res = json.loads(urllib.request.urlopen(obs_req).read().decode("utf-8"))
print("OBS AUTO-SETUP RESULT:", obs_res)

# 3. Test timeline sync
sync_req = urllib.request.Request(
    "http://127.0.0.1:8000/api/timeline/multi_product_sync",
    data=json.dumps({
        "products": [{
            "product_id": "SKU_POLO_01",
            "name": "Áo Polo Thể Thao Cao Cấp Co Giãn 4 Chiều",
            "price": 299000,
            "price_vnd": 194000,
            "discount_percent": 35,
            "category": "Thời Trang Nam",
            "segments": [
                {
                    "segment_index": 1,
                    "title": "1. Lời Chào & Mở Đầu (Hook)",
                    "script_text": "Dạ em chào cả nhà yêu! Hôm nay shop lên deal cực sốc ạ!",
                    "duration_s": 4.0,
                    "video_url": "/assets/videos/video1.mp4",
                    "broll_layout": "FULL_SCREEN"
                },
                {
                    "segment_index": 2,
                    "title": "2. Cận Cảnh Chi Tiết Sản Phẩm (B-Roll)",
                    "script_text": "Cận cảnh chất vải co giãn 4 chiều cực kỳ mềm mịn mát mẻ!",
                    "duration_s": 5.0,
                    "video_url": "/assets/videos/1.mp4",
                    "broll_layout": "FULL_SCREEN"
                }
            ]
        }],
        "active_product_id": "SKU_POLO_01"
    }).encode("utf-8"),
    headers={"Content-Type": "application/json", "X-SCMD-Token": token}
)
sync_res = json.loads(urllib.request.urlopen(sync_req).read().decode("utf-8"))
print("TIMELINE SYNC RESULT:", sync_res)

# 4. Check /api/state
state_req = urllib.request.Request(
    "http://127.0.0.1:8000/api/state",
    headers={"X-SCMD-Token": token}
)
state_res = json.loads(urllib.request.urlopen(state_req).read().decode("utf-8"))
print("\n--- LIVE OVERLAY STATE ---")
print("Product:", state_res.get("product_name"))
print("Current Video:", state_res.get("current_segment_video_url"))
print("Layout:", state_res.get("current_segment_broll_layout"))
print("Script:", state_res.get("current_segment_script"))
