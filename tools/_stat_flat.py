# -*- coding: utf-8 -*-
import sqlite3, random, os, re
from PIL import Image
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("pragma cache_size=-200000")
rows = c.execute("""select id, resource_id, stem from questions
  where pickable=1 and stem like '%【IMG:%' limit 60000""").fetchall()
random.seed(11); pick = random.sample(rows, 400)
MEDIA = r"E:\jin\netclass\data\media"
IMG = re.compile(r'【IMG:([^】]+)】')
hit_q = 0; tot_img = 0; hit_img = 0; samples = []
for qid, rid, stem in pick:
    fns = IMG.findall(stem or "")
    if not fns: continue
    h = 0
    for fn in fns:
        tot_img += 1
        fp = os.path.join(MEDIA, str(rid), fn)
        try:
            with Image.open(fp) as im: w, hh = im.size
        except Exception:
            continue
        if w >= 2000 and hh >= 250 and hh / float(w) <= 0.30:
            hit_img += 1; h += 1
            if len(samples) < 6: samples.append((qid, rid, fn, w, hh, len(fns)))
    if h: hit_q += 1
print(f"抽样 {len(pick)} 题 / {tot_img} 张图")
print(f"命中新分支：{hit_img} 张 ({hit_img*100//max(tot_img,1)}%)，涉及 {hit_q} 题 ({hit_q*100//max(len(pick),1)}%)")
for s in samples: print("   ", s)
