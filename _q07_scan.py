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
rows = cur.execute("""SELECT id,resource_id,analysis,images FROM questions
    WHERE pickable=1 AND analysis LIKE '%【IMG%' AND analysis LIKE '%故选%'""").fetchall()
print("解析带图且有故选:", len(rows))
big = []
for qid, rid, ana, images in rows:
    for m in re.findall(r"【IMG:([^】]+)】", ana):
        p = os.path.join(MED, str(rid), m)
        w, h = png_size(p)
        if not w: continue
        if w >= 1500 or h >= 1300:
            big.append((qid, rid, m, w, h))
print("解析末整页/大块图:", len(big))
for x in big[:30]:
    print("BIG", x)
json.dump([[a,b,c,d,e] for a,b,c,d,e in big],
    open(r"E:\jin\netclass\data\_q07_big.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
