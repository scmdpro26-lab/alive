import urllib.request
import json
import re

html = urllib.request.urlopen("http://127.0.0.1:8000/studio.html").read().decode("utf-8")
m = re.search(r'__SCMD_AUTH_TOKEN__\s*=\s*"([^"]+)"', html)
token = m.group(1)

req = urllib.request.Request(
    "http://127.0.0.1:8000/api/tts/synthesize",
    data=json.dumps({"text": "Xin chào cả nhà đã đến với buổi livestream hôm nay"}).encode("utf-8"),
    headers={"Content-Type": "application/json", "X-SCMD-Token": token}
)
resp = urllib.request.urlopen(req)
print("TTS STATUS:", resp.status)
print("CONTENT TYPE:", resp.headers.get("Content-Type"))
data = resp.read()
print("AUDIO BYTES:", len(data))
