"""
Test HTTP request to /api/campaign/generate using browser session token.
"""
import urllib.request
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

# 1. Fetch token from studio.html
html = urllib.request.urlopen("http://127.0.0.1:8000/studio.html").read().decode("utf-8")
match = re.search(r'__SCMD_AUTH_TOKEN__\s*=\s*"([^"]+)"', html)
token = match.group(1) if match else ""

req_data = {
    "product_name": "Áo Polo Thể Thao Nam Cao Cấp Co Giãn 4 Chiều",
    "price": 299999.0,
    "discount_percent": 53,
    "tone": "VIRAL_GENZ",
    "persona": "HA_MY",
    "key_features": "Vải cá sấu poly-cotton co giãn 4 chiều, chống nhăn, thấm hút mồ hôi, form ôm tôn dáng"
}

req = urllib.request.Request(
    "http://127.0.0.1:8000/api/campaign/generate",
    data=json.dumps(req_data).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "X-SCMD-Token": token,
    }
)

try:
    with urllib.request.urlopen(req) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        print("Status:", res.get("status"))
        print("Product:", res.get("product_name"))
        for s in res.get("segments", []):
            print(f"\n--- Segment {s['segment_index']}: {s['title']} ---")
            print("Script:", s["script_vietnamese"])
            print("Prompt Full:\n", s["veo3_prompt"])
except Exception as e:
    print("Error:", e)
