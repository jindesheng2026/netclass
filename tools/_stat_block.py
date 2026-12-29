# -*- coding: utf-8 -*-
import sqlite3, re, os, random
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select id, resource_id, stem from questions
  where pickable=1 and stem like '%【IMG:%' limit 40000""").fetchall()
random.seed(33); pick = random.sample(rows, 800)
MEDIA = r"E:\jin\netclass\data\media"
IMG = re.compile(r"【IMG:([^】]+)】")
hit_q = 0; tot = 0; hit = 0; samples = []
for qid, rid, stem in pick:
    h = 0
    for fn in IMG.findall(stem or ""):
        tot += 1
        try:
            with Image.open(os.path.join(MEDIA, str(rid), fn)) as im: w, hh = im.size
        except Exception:
            continue
        if w >= 700 and hh >= 700 and 0.35 <= hh / float(w) <= 3.0:
            hit += 1; h += 1
            if len(samples) < 8: samples.append((qid, rid, fn, w, hh, len(IMG.findall(stem))))
    if h: hit_q += 1
print(f"抽样 {len(pick)} 题 / {tot} 图，命中块状公式档 {hit} 图，涉及 {hit_q} 题 ({hit_q*100//max(len(pick),1)}%)")
for s in samples: print("  ", s)
