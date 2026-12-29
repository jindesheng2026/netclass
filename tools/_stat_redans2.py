# -*- coding: utf-8 -*-
import sqlite3, re, os, random
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = c.execute("""select id, resource_id, stem from questions
  where pickable=1 and stem like '%【IMG:%' limit 40000""").fetchall()
random.seed(21); pick = random.sample(rows, 700)
MEDIA = r"E:\jin\netclass\data\media"
IMG = re.compile(r"【IMG:([^】]+)】")

def analyze(fp):
    try:
        im = Image.open(fp); W, H = im.size
        if H < 400 or W < 700 or W * H > 4.0e7: return ("skip_size", W, H)
        im = im.convert("RGB")
        sc = 700.0 / W
        im = im.resize((700, max(1, int(H * sc))))
        w, h = im.size; px = im.load()
    except Exception as e:
        return ("err:" + type(e).__name__, 0, 0)
    red = lambda cc: cc[0] > 140 and cc[1] < 110 and cc[2] < 110
    blk = lambda cc: cc[0] < 110 and cc[1] < 110 and cc[2] < 110
    rn = bn = tot = 0
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            cc = px[x, y]; tot += 1
            if red(cc): rn += 1
            elif blk(cc): bn += 1
    cut = None
    for y in range(int(h * 0.25), h):
        rc = sum(1 for x in range(0, w, 2) if red(px[x, y]))
        if rc > (w / 2) * 0.03: cut = y; break
    return (round(rn/max(tot,1),4), round(bn/max(tot,1),4), round(cut/h,3) if cut else None)

stat = {"skip_size":0,"err":0,"na":0,"hit":0}; hits=[]
for qid, rid, stem in pick:
    for fn in IMG.findall(stem or ""):
        r = analyze(os.path.join(MEDIA, str(rid), fn))
        if isinstance(r[0], str):
            stat["err" if r[0].startswith("err") else "skip_size"] += 1; continue
        red_r, blk_r, cut = r
        if red_r is None: stat["na"] += 1; continue
        if red_r >= 0.004 and blk_r >= 0.0015 and cut and 0.35 <= cut <= 0.92:
            stat["hit"] += 1; hits.append((qid, rid, fn, red_r, blk_r, cut))
print(stat)
for h in hits[:10]: print("  ", h)
