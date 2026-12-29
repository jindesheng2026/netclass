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
            w, h = struct.unpack(">II", head[16:24])
            return w, h
    except Exception:
        pass
    return None, None
rows = cur.execute("""SELECT id,resource_id,options,analysis,images FROM questions
    WHERE qtype='choice' AND pickable=1 AND options LIKE '%【IMG%'""").fetchall()
print("choice 选项带 IMG:", len(rows))
strip = []  # 宽长条文本块
big = []    # 近方大图
for qid, rid, opt, ana, images in rows:
    try: arr = json.loads(opt)
    except: continue
    for item in arr:
        for m in re.findall(r"【IMG:([^】]+)】", item):
            p = os.path.join(MED, str(rid), m)
            w, h = png_size(p)
            if not w: continue
            if w >= 1500 and 150 <= h <= 700:
                strip.append((qid, rid, m, w, h, item[:40]))
            elif w >= 700 and h >= 700:
                big.append((qid, rid, m, w, h, item[:40]))
print("宽长条文本块(选项):", len(strip), " 近方大图(选项):", len(big))
for x in strip[:25]:
    print("STRIP", x)
