# -*- coding: utf-8 -*-
import sys, os, sqlite3, re, random
sys.path.insert(0, r"E:\jin\netclass")
import imgkind
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("select id,resource_id,stem,options from questions where pickable=1 and (stem like '%【IMG:%' or options like '%【IMG:%')").fetchall()
random.seed(7); pick = random.sample(rows, 1200)
MEDIA = r"E:\jin\netclass\data\media"; IMG = re.compile(r"【IMG:([^】]+)】")
out = []; seen = set()
for qid, rid, stem, opts in pick:
    for fn in IMG.findall((stem or "") + (opts or "")):
        k = (rid, fn)
        if k in seen: continue
        seen.add(k)
        p = os.path.join(MEDIA, str(rid), fn)
        if not os.path.exists(p) or os.path.getsize(p) == 0: continue
        if imgkind.kind(p, office=False) == "hide":
            try:
                with Image.open(p) as im: sz = im.size; md = im.mode
            except Exception: sz = md = "?"
            out.append((qid, rid, fn, sz, md))
print("仍hide:", len(out))
for o in out[:15]: print(o)
