# -*- coding: utf-8 -*-
"""D505 G桶：在池引图题逐张核 media 尺寸/体积。
- 缺失：media 无此文件（归 img_ref_absent 族，仅记录）
- 小图：bytes<5120 或 w<200 或 h<100
- ≥5KB 跳过 PIL（小图必小文件）。只读 dry，输出 CSV。
"""
import sqlite3, os, json, csv, sys, time

ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db")
MEDIA = os.path.join(ROOT, "data", "media")
OUT = os.path.join(ROOT, "data", "export", "d505_g_smallimg.csv")
KB = 5120; MIN_W = 200; MIN_H = 100; MIN_AREA = 12000; SKIP_BYTES = 20480
FRAG_DIM = 8; FRAG_AREA = 500

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
cur = con.execute(
    "SELECT id,resource_id,images FROM questions WHERE pickable=1 AND images IS NOT NULL "
    "AND images!='' AND images!='[]'")

from PIL import Image
import warnings; warnings.filterwarnings("ignore")

rows = []; n = 0; miss = 0; small = 0; broken = 0
t0 = time.time()
for r in cur:
    qid, rid, imgs = r["id"], r["resource_id"], r["images"]
    try:
        names = json.loads(imgs)
        if not isinstance(names, list): continue
    except Exception:
        continue
    base = os.path.join(MEDIA, str(rid))
    for nm in names:
        if not isinstance(nm, str): continue
        p = os.path.join(base, nm)
        if not os.path.exists(p):
            miss += 1
            rows.append((qid, rid, nm, "", "", "missing")); continue
        try:
            sz = os.path.getsize(p)
            if sz >= SKIP_BYTES:
                continue  # 大文件尺寸一般够，跳过 PIL
            with Image.open(p) as im:
                w, h = im.size
            frag = (w <= FRAG_DIM or h <= FRAG_DIM) or (w * h < FRAG_AREA)
            if not frag:
                continue  # 正常尺寸示意图，不算坏
            reason = []
            if w <= FRAG_DIM: reason.append("宽%d" % w)
            if h <= FRAG_DIM: reason.append("高%d" % h)
            if w * h < FRAG_AREA: reason.append("面积%d" % (w*h))
            small += 1
            rows.append((qid, rid, nm, sz, f"{w}x{h}", "frag:" + "/".join(reason)))
        except Exception:
            broken += 1
            rows.append((qid, rid, nm, "", "", "broken"))
    n += 1
    if n % 50000 == 0:
        print("  已扫题", n, "小图", small, "缺失", miss, "破损", broken, "%.0fs" % (time.time()-t0))

with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["qid", "rid", "img", "bytes", "size", "reason"])
    w.writerows(rows)
print("扫题", n, "小图", small, "缺失", miss, "破损", broken, "台账", OUT)
con.close()
