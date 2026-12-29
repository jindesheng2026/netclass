import os, struct, sys
sys.stdout.reconfigure(encoding="utf-8")
d = r"E:\jin\netclass\data\media\14778"
print("存在目录:", os.path.isdir(d))
if os.path.isdir(d):
    fs = sorted(os.listdir(d))
    print("文件数", len(fs), fs[:6])
    def px(p):
        h = open(p, "rb").read(26)
        return struct.unpack(">I", h[16:20])[0], struct.unpack(">I", h[20:24])[0]
    for f in fs:
        if f.endswith(".png"):
            try: print("  ", f, px(os.path.join(d, f)), os.path.getsize(os.path.join(d,f)))
            except Exception as e: print("  ", f, "读失败", e)
