# -*- coding: utf-8 -*-
import sqlite3, re, os, random, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
sys.path.insert(0, r"E:\jin\netclass")
import imgkind

c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id, resource_id, stem, options, images from questions where pickable=1 and (stem like '%【IMG:%' or options like '%【IMG:%')").fetchall()
print("池内带图题", len(rows))
random.seed(7); pick = random.sample(rows, 1200) if len(rows) > 1200 else rows
MEDIA = r"E:\jin\netclass\data\media"
IMG = re.compile(r"【IMG:([^】]+)】")

tot = 0; alpha = 0; would_hide = 0; now_hide = 0; q_hit = 0; samples = []
seen = set()
for qid, rid, stem, opts, imgs in pick:
    txt = (stem or "") + (opts or "")
    hit = 0
    for fn in IMG.findall(txt):
        key = (rid, fn)
        if key in seen: continue
        seen.add(key); tot += 1
        p = os.path.join(MEDIA, str(rid), fn)
        if not os.path.exists(p) or os.path.getsize(p) == 0: continue
        try:
            with Image.open(p) as im:
                mode = im.mode; sz = im.size
                tr = 0.0
                if mode in ("RGBA", "LA", "P", "PA"):
                    a = im.convert("RGBA").getchannel("A")
                    h = a.histogram(); n = sz[0] * sz[1]
                    tr = sum(h[:16]) / float(n)
                old_l = im.convert("L")
        except Exception:
            continue
        if tr > 0.10:
            alpha += 1
            op = old_l.tobytes()
            dark = sum(1 for v in op if v < 160) / float(len(op))
            light = sum(1 for v in op if v > 200) / float(len(op))
            if dark > 0.85 and light < 0.03:
                would_hide += 1; hit += 1
                if len(samples) < 10: samples.append((qid, rid, fn, sz, round(tr, 3)))
        if imgkind.kind(p, office=False) == "hide":
            now_hide += 1
    if hit: q_hit += 1
print(f"抽样 {len(pick)} 题，去重图 {tot} 张")
print(f"透明像素>10% 的图 {alpha} 张 ({alpha*100//max(tot,1)}%)")
print(f"修复前会被判 hide 吞掉 {would_hide} 张，涉及 {q_hit} 题")
print(f"修复后仍判 hide 的 {now_hide} 张")
for s in samples: print("  ", s)
