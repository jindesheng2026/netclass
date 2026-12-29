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
PAGEY = re.compile(r"_p\d+_\d+\.png$")

def analyze(fp):
    try:
        im = Image.open(fp).convert("RGB")
    except Exception:
        return None
    W, H = im.size
    if H < 400 or W < 700: return None
    sc = 700.0 / W
    im = im.resize((700, max(1, int(H * sc))))
    w, h = im.size
    px = im.load()
    red = lambda c: c[0] > 140 and c[1] < 110 and c[2] < 110
    blk = lambda c: c[0] < 110 and c[1] < 110 and c[2] < 110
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
    return dict(red=rn / max(tot, 1), black=bn / max(tot, 1), cut=(cut / h if cut else None))

hit_q = set(); hit_img = 0; tot_page = 0
for qid, rid, stem in pick:
    for fn in IMG.findall(stem or ""):
        pass
        tot_page += 1
        a = analyze(os.path.join(MEDIA, str(rid), fn))
        if not a: continue
        if a["red"] >= 0.004 and a["black"] >= 0.0015 and a["cut"] and 0.35 <= a["cut"] <= 0.92:
            hit_img += 1; hit_q.add((qid, rid, fn, round(a["red"], 4), round(a["cut"], 3)))
print(f"抽样 {len(pick)} 题，其中整页图 {tot_page} 张")
print(f"命中『图+红字答案』：{hit_img} 张，涉及 {len(set(x[0] for x in hit_q))} 题")
for x in list(hit_q)[:8]: print("   ", x)


