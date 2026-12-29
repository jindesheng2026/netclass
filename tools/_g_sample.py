# -*- coding: utf-8 -*-
import sqlite3, os, json, warnings, csv
warnings.filterwarnings("ignore")
from PIL import Image
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
MEDIA = os.path.join(ROOT, "data", "media")
con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
out = []
n = 0
for r in con.execute("SELECT id,resource_id,images FROM questions WHERE pickable=1 AND images IS NOT NULL AND images!='' AND images!='[]' LIMIT 20000"):
    try: names = json.loads(r["images"])
    except: continue
    base = os.path.join(MEDIA, str(r["resource_id"]))
    for nm in names:
        p = os.path.join(base, nm)
        if not os.path.exists(p): continue
        try:
            sz = os.path.getsize(p)
            if sz >= 20480: continue
            with Image.open(p) as im: w, h = im.size
            out.append((r["id"], nm, sz, w, h, w*h))
        except Exception: pass
    n += 1
with open(os.path.join(ROOT, "data", "export", "_g_sample_dist.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["qid","img","bytes","w","h","area"]); w.writerows(out)
# 分布
import collections
print("题", n, "小文件图", len(out))
bins = collections.Counter()
for _,_,sz,w,h,a in out:
    if w<120 and h<80: bins["<120x80"]+=1
    elif a<6000: bins["area<6000"]+=1
    elif w<200 and h<100: bins["<200x100"]+=1
    elif a<12000: bins["area<12000"]+=1
    else: bins["other"]+=1
print(bins)
con.close()
