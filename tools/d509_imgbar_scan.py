# -*- coding: utf-8 -*-
"""D509 扁条示意图被当公式压小族（#1745492 型）粗扫（只读 dry）。
粗筛：在池、题干带图提示词、图 ≤3 张；再读图量 w/h/ratio/墨迹，分 A 扁条示意 / B 真长条公式对照。
"""
import sqlite3, os, sys, json, re, collections, csv, time
ROOT = r"E:\jin\netclass"; DB = os.path.join(ROOT, "data", "app.db"); MEDIA = os.path.join(ROOT, "data", "media")
sys.path.insert(0, ROOT)
IMG = re.compile(r"【IMG:([^】]+)】")
FIG_KW = ('如图','图1','图2','图3','图中','数轴','坐标','示意','折线','电路','光路','统计图','扇形',
          '频数','平面直角','抛物线','阴影','装置','天平','量筒','温度计','天平','示意图','时间轴','行程图')

def ink_metrics(p):
    import numpy as np
    from PIL import Image
    with Image.open(p) as im:
        w, h = im.size
        g = im.convert('L'); a = np.array(g)
    if a.shape[0] < 10 or a.shape[1] < 10:
        return w, h, 1, 1.0
    dark = (a < 200).sum(axis=1)
    rows = dark > max(1, a.shape[1] * 0.004)
    segs, run = 0, False
    for v in rows:
        if v and not run: segs += 1; run = True
        elif not v: run = False
    return w, h, segs, float(rows.mean())

con = sqlite3.connect(r"file:%s?mode=ro" % DB, uri=True)
con.row_factory = sqlite3.Row
A, B, miss = [], [], 0
buck = collections.Counter()
n = t0 = 0
for r in con.execute("SELECT id,resource_id,stem,images,pickable FROM questions WHERE pickable=1 AND images<>'[]'"):
    n += 1
    try:
        names = json.loads(r["images"] or "[]")
    except Exception:
        continue
    if not names or len(names) > 3:
        continue
    stem = r["stem"] or ""
    hint = any(k in stem for k in FIG_KW)
    if not hint:
        continue
    buck["带提示词"] += 1
    rid = r["resource_id"]
    for fn in names:
        p = os.path.join(MEDIA, str(rid), fn)
        if not os.path.exists(p):
            miss += 1; continue
        try:
            w, h, segs, ink = ink_metrics(p)
        except Exception:
            continue
        if h == 0: continue
        ratio = w / float(h)
        # 扁条：宽≥150、高<80、ratio≥2.5、墨迹占满
        if w >= 150 and h < 80 and ratio >= 2.5 and ink >= 0.75:
            A.append((r["id"], rid, len(names), w, h, round(ratio, 2), segs, round(ink, 2),
                      stem[:70].replace("\n", " / ")))
        elif w >= 150 and h < 80 and ratio >= 2.5:
            B.append((r["id"], rid, w, h, round(ratio, 2), segs, round(ink, 2),
                      stem[:70].replace("\n", " / ")))
    if n % 100000 == 0:
        print("...", n, "%.0fs" % (time.time()-t0), flush=True)

print("扫描在池带图", n, "| A 扁条示意", len(A), "| B 扁条公式/留白", len(B), "| 缺图", miss)
os.makedirs(os.path.join(ROOT, "data", "export"), exist_ok=True)
for tag, rows in (("A", A), ("B", B)):
    p = os.path.join(ROOT, "data", "export", "d509_imgbar_%s.csv" % tag)
    with open(p, "w", newline="", encoding="utf-8-sig") as fp:
        w = csv.writer(fp)
        if tag == "A":
            w.writerow(["id", "rid", "nimgs", "w", "h", "ratio", "segs", "ink", "stem"])
        else:
            w.writerow(["id", "rid", "w", "h", "ratio", "segs", "ink", "stem"])
        w.writerows(rows)
    print(tag, "清单", len(rows), p)
print("=== A 样例 25 ===")
for x in A[:25]:
    print("  ", x[0], "w", x[3], "h", x[4], "r", x[5], "seg", x[6], "ink", x[7], "|", x[8])
con.close()
