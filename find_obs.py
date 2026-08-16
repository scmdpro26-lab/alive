import os

def find_obs():
    # 1. Search common paths
    paths = [
        r"C:\Program Files\obs-studio\bin\64bit\obs64.exe",
        r"D:\obs-studio\bin\64bit\obs64.exe",
        r"E:\obs-studio\bin\64bit\obs64.exe",
        os.path.expanduser(r"~\Desktop\123\OBS Studio.lnk"),
        os.path.expanduser(r"~\Desktop\OBS Studio.lnk"),
    ]
    for p in paths:
        if os.path.exists(p):
            print("FOUND PATH:", p)

    # 2. Extract from lnk
    lnk = os.path.expanduser(r"~\Desktop\123\OBS Studio.lnk")
    if os.path.exists(lnk):
        with open(lnk, "rb") as f:
            data = f.read()
            import re
            for match in re.finditer(b"([A-Za-z]:\\\\[a-zA-Z0-9_ \\-\\.\\\\]+obs64\\.exe)", data):
                exe = match.group(1).decode("utf-8", errors="ignore")
                print("LNK TARGET:", exe, "EXISTS:", os.path.exists(exe))

if __name__ == "__main__":
    find_obs()
