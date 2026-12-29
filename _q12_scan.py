# -*- coding: utf-8 -*-
import sqlite3, os, re, sys
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
import app
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
rows = cur.execute("""SELECT id,resource_id,stem FROM questions
    WHERE pickable=1 AND stem LIKE '%如图%' AND stem LIKE '%【IMG%'""").fetchall()
print("题干如图带图:", len(rows))
hit = []
for qid, rid, stem in rows:
    imgs = re.findall(r"【IMG:([^】]+)】", stem)
    if len(imgs) > 3: continue
    for fn in imgs:
        w, h = app._img_px(rid, fn)
        if not w: continue
        if w >= 800 and h/w < 0.35:
            segs, ink = app._img_ink(rid, fn)
            if segs <= 1:
                hit.append((qid, rid, fn, w, h, round(h/w,2), round(ink,2)))
                break
print("宽扁如图合成图(候选):", len(hit))
for x in hit[:25]: print(x)
import json
json.dump([[a,b,c,d,e,f,g] for a,b,c,d,e,f,g in hit],
    open(r"E:\jin\netclass\data\_q12_fig.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
