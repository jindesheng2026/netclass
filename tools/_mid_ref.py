# -*- coding: utf-8 -*-
"""只扫池内被引用的图：按卷目录顺序枚举，避免全库遍历"""
import os, struct, sys, json, csv, sqlite3, time
sys.stdout.reconfigure(encoding="utf-8")
MEDIA = r"E:\jin\netclass\data\media"
def png_wh(fp):
    with open(fp, "rb") as f:
        h = f.read(24)
    if h[:8] != b"\x89PNG\r\n\x1a\n": return None
    return struct.unpack(">II", h[16:24])
con = sqlite3.connect(r"E:\jin\netclass\data\app.db")
refs = {}
for rid, im in con.execute("select resource_id, images from questions where pickable=1 and coalesce(images,'') not in ('','[]')"):
    try: arr = json.loads(im)
    except Exception: continue
    s = refs.setdefault(str(rid), set())
    for x in arr:
        fn = x if isinstance(x, str) else (x.get("path") or x.get("f") or "")
        s.add(os.path.basename(fn))
print("有引用图的卷目录", len(refs), "引用文件数", sum(len(v) for v in refs.values()), flush=True)
hit = []; n = 0; t0 = time.time(); miss = 0
for i, (rid, names) in enumerate(refs.items(), 1):
    p = os.path.join(MEDIA, rid)
    if not os.path.isdir(p): continue
    try: fs = set(os.listdir(p))
    except Exception: continue
    for fn in names:
        if fn not in fs: miss += 1; continue
        if not fn.lower().endswith(".png"): continue
        try: wh = png_wh(os.path.join(p, fn))
        except Exception: continue
        n += 1
        if wh and 120 <= wh[0] <= 299:
            hit.append((rid + "/" + fn, wh[0], wh[1]))
    if i % 3000 == 0:
        print("卷 %d/%d 已读 %d 命中 %d 用时 %.0fs" % (i, len(refs), n, len(hit), time.time()-t0), flush=True)
print("读取PNG %d 命中 %d 缺文件 %d 用时 %.0fs" % (n, len(hit), miss, time.time()-t0), flush=True)
p = r"E:\jin\netclass\data\export\中图_120_299_20261206.csv"
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["rel", "w", "h"]); w.writerows(hit)
print("清单 ->", p, flush=True)
