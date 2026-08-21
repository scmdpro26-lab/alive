import urllib.request
import json
import re

html = urllib.request.urlopen("http://127.0.0.1:8000/studio.html").read().decode("utf-8")
m = re.search(r'__SCMD_AUTH_TOKEN__\s*=\s*"([^"]+)"', html)
token = m.group(1)

sync_req = urllib.request.Request(
    "http://127.0.0.1:8000/api/timeline/multi_product_sync",
    data=json.dumps({
        "products": [{
            "product_id": "SKU_POLO_01",
            "name": "Áo Polo Thể Thao Cao Cấp",
            "price": 299000,
            "price_vnd": 194000,
            "discount_percent": 35,
            "category": "Thời Trang Nam",
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Hook",
                    "script_text": "Dạ em chào cả nhà yêu! Xem cận cảnh chất vải chiếc áo Polo siêu mát mẻ này nhé!",
                    "duration_s": 5.0,
                    "video_url": "/api/vault/video/SKU_POLO_01/seg_1_Cinematic_vertical_video_.mp4",
                    "broll_layout": "FULL_SCREEN"
                }
            ]
        }],
        "active_product_id": "SKU_POLO_01"
    }).encode("utf-8"),
    headers={"Content-Type": "application/json", "X-SCMD-Token": token}
)
res = json.loads(urllib.request.urlopen(sync_req).read().decode("utf-8"))
print("SYNC RESULT:", res)

state_req = urllib.request.Request("http://127.0.0.1:8000/api/state", headers={"X-SCMD-Token": token})
state = json.loads(urllib.request.urlopen(state_req).read().decode("utf-8"))
print("LIVE STATE VIDEO:", state.get("current_segment_video_url"))
print("LIVE STATE SCRIPT:", state.get("current_segment_script"))
