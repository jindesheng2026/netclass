# -*- coding: utf-8 -*-
import sqlite3, json, re, os, struct
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
MED = r"E:\jin\netclass\data\media"
def png_size(path):
    try:
        with open(path, "rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
    except Exception: pass
    return None, None
rows = cur.execute("""SELECT id,resource_id,analysis FROM questions
    WHERE pickable=1 AND analysis LIKE '%【IMG%' AND analysis LIKE '%故选%'""").fetchall()
near = []
for qid, rid, ana in rows:
    for m in re.findall(r"【IMG:([^】]+)】", ana):
        w, h = png_size(os.path.join(MED, str(rid), m))
        if not w: continue
        if w >= 1400 and h >= 1200:  # 近方整页块
            near.append((qid, rid, m, w, h))
print("近方整页块(解析):", len(near))
for x in near[:20]: print(x)
json.dump([[a,b,c,d,e] for a,b,c,d,e in near],
    open(r"E:\jin\netclass\data\_q08_near.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
