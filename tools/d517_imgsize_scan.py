# -*- coding: utf-8 -*-
"""D517-B 公式图分辨率塌陷摸底（优化）：字节粗筛 <2000B 才开 PIL 读尺寸，避免大图解码。"""
import sqlite3, os, json, sys, collections
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
MEDIA = r"E:\jin\netclass\data\media"
MULTI = ["不等式组", "方程组", "联立", "不等式", "分式", "解方程组"]

buckets = collections.Counter()
small = []
n_q = n_img = n_miss = n_tiny = 0

for r in con.execute("SELECT id,resource_id,stem,images,qtype FROM questions WHERE pickable=1"):
    try:
        imgs = json.loads(r["images"] or "[]")
    except Exception:
        continue
    if not imgs:
        continue
    n_q += 1
    stem = r["stem"] or ""
    hint = any(k in stem for k in MULTI)
    for fn in imgs:
        p = os.path.join(MEDIA, str(r["resource_id"]), fn)
        if not os.path.exists(p):
            n_miss += 1; continue
        n_img += 1
        sz = os.path.getsize(p)
        if sz >= 2000:
            buckets["ge2000B"] += 1
            continue
        try:
            with Image.open(p) as im:
                w, h = im.size
        except Exception:
            continue
        n_tiny += 1
        if w < 120 and h < 60:
            buckets["tiny"] += 1
            small.append((r["id"], r["resource_id"], fn, w, h, sz,
                          stem.replace("\n", " ")[:46], hint))
        else:
            buckets["small_ok"] += 1

print("在池挂图题:", n_q, " 图:", n_img, " 缺文件:", n_miss, " <2000B 开图:", n_tiny)
print("桶:", dict(buckets))
print("tiny(宽<120 且 高<60):", len(small), " 含多行提示:", sum(1 for x in small if x[7]))

hs = [x for x in small if x[7]]
import random
random.seed(11)
for x in random.sample(hs, min(30, len(hs))):
    print("-" * 70)
    print("#%d rid=%s %s %dx%d %dB" % (x[0], x[1], x[2], x[3], x[4], x[5]))
    print("   stem:", x[6])
con.close()
