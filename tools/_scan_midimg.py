# -*- coding: utf-8 -*-
"""扫描池内所有配图，宽度 120-299px 的（不论题干是否带「如图」）"""
import sqlite3, json, os, sys
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8")
MEDIA = r"E:\jin\netclass\data\media"
cache = {}
def size(fp):
    if fp in cache: return cache[fp]
    try:
        with Image.open(fp) as im: wh = im.size
    except Exception: wh = None
    cache[fp] = wh; return wh
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
rows = con.execute("select id, resource_id rid, stem, images from questions where pickable=1 and coalesce(images,'') not in ('','[]')").fetchall()
print("池内带图题", len(rows), flush=True)
tgt = {}   # 绝对路径 -> [w,h]
stat = {"nofile":0, "bad":0, "ok":0}
for r in rows:
    try: imgs = json.loads(r["images"])
    except Exception: continue
    for x in imgs:
        fn = x if isinstance(x, str) else (x.get("path") or x.get("f") or "")
        fp = os.path.join(MEDIA, str(r["rid"]), os.path.basename(fn))
        if not os.path.exists(fp): stat["nofile"] += 1; continue
        wh = size(fp)
        if not wh: stat["bad"] += 1; continue
        stat["ok"] += 1
        if 120 <= wh[0] <= 299:
            tgt[fp] = list(wh)
print("图片引用 ok %d 缺文件 %d 打不开 %d" % (stat["ok"], stat["nofile"], stat["bad"]), flush=True)
print("宽度 120-299 的唯一图:", len(tgt), flush=True)
mb = sum(os.path.getsize(p) for p in tgt) / 1048576
print("这些图当前总大小 %.1f MB" % mb, flush=True)
import collections
c = collections.Counter("120-179" if v[0] < 180 else "180-239" if v[0] < 240 else "240-299" for v in tgt.values())
print("分档", dict(c), flush=True)
import csv
p = r"E:\jin\netclass\data\export\中图_120_299_20261206.csv"
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["路径", "宽", "高"])
    for k, v in sorted(tgt.items()): w.writerow([k, v[0], v[1]])
print("清单 ->", p, flush=True)
