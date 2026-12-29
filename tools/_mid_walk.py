# -*- coding: utf-8 -*-
"""按目录顺序遍历 media，记录 120-299px 的图（避免随机寻道）"""
import os, struct, sys, json, csv
sys.stdout.reconfigure(encoding="utf-8")
MEDIA = r"E:\jin\netclass\data\media"
def png_wh(fp):
    with open(fp, "rb") as f:
        h = f.read(24)
    if h[:8] != b"\x89PNG\r\n\x1a\n": return None
    return struct.unpack(">II", h[16:24])
dirs = [x for x in os.listdir(MEDIA) if x.isdigit()]
print("卷目录", len(dirs), flush=True)
hit = {}; n = 0
for i, d in enumerate(dirs, 1):
    p = os.path.join(MEDIA, d)
    try: fs = os.listdir(p)
    except Exception: continue
    for fn in fs:
        if not fn.lower().endswith(".png"): continue
        fp = os.path.join(p, fn)
        try: wh = png_wh(fp)
        except Exception: continue
        n += 1
        if wh and 120 <= wh[0] <= 299:
            hit[d + "/" + fn] = wh
    if i % 5000 == 0:
        print("目录 %d/%d 扫过png %d 命中 %d" % (i, len(dirs), n, len(hit)), flush=True)
print("PNG 总数 %d 命中 120-299 %d" % (n, len(hit)), flush=True)
with open(r"E:\jin\netclass\data\export\_mid_png_index.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["rel","w","h"])
    for k,v in hit.items(): w.writerow([k, v[0], v[1]])
print("done", flush=True)
