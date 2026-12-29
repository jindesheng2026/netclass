# -*- coding: utf-8 -*-
"""按卷id顺序直接开文件读 PNG 头，不 listdir（避开超大目录），边扫边写"""
import os, struct, sys, json, csv, sqlite3, time
sys.stdout.reconfigure(encoding="utf-8")
MEDIA = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\中图_120_299_20261206.csv"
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
    s = refs.setdefault(int(rid), set())
    for x in arr:
        fn = x if isinstance(x, str) else (x.get("path") or x.get("f") or "")
        s.add(os.path.basename(fn))
rids = sorted(refs)
print("卷", len(rids), "引用文件", sum(len(v) for v in refs.values()), flush=True)
f = open(OUT, "w", newline="", encoding="utf-8-sig")
wr = csv.writer(f); wr.writerow(["rel", "w", "h"]); f.flush()
n = hit = 0; t0 = time.time()
for i, rid in enumerate(rids, 1):
    p = os.path.join(MEDIA, str(rid))
    for fn in refs[rid]:
        if not fn.lower().endswith(".png"): continue
        fp = os.path.join(p, fn)
        try: wh = png_wh(fp)
        except Exception: continue
        n += 1
        if wh and 120 <= wh[0] <= 299:
            wr.writerow([str(rid) + "/" + fn, wh[0], wh[1]]); hit += 1
    if i % 2000 == 0:
        f.flush()
        print("卷 %d/%d 读 %d 命中 %d 用时 %.0fs" % (i, len(rids), n, hit, time.time() - t0), flush=True)
f.flush(); f.close()
print("完成 读 %d 命中 %d 用时 %.0fs" % (n, hit, time.time() - t0), flush=True)
