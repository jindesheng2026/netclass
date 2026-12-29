# -*- coding: utf-8 -*-
"""D517-B 终档：多行组/分式小图，按墨迹占比分 近空白死图 / 低dpi可辨。导出台账 dry。"""
import sqlite3, os, json, csv, collections
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
MEDIA = r"E:\jin\netclass\data\media"
MULTI = ["不等式组", "方程组", "联立", "解方程组"]

def ink_ratio(p):
    try:
        with Image.open(p) as im:
            a = np.array(im.convert("L"))
        if a.shape[0] < 10 or a.shape[1] < 10: return 1.0
        dark = (a < 200).sum(axis=1)
        rows = dark > max(1, a.shape[1] * 0.004)
        return float(rows.mean())
    except Exception:
        return 1.0

per_q = {}
for r in con.execute("SELECT id,resource_id,stem,images,qtype,answer,analysis FROM questions WHERE pickable=1"):
    try: imgs = json.loads(r["images"] or "[]")
    except Exception: continue
    if not imgs: continue
    stem = r["stem"] or ""
    if not any(k in stem for k in MULTI): continue
    worst = None
    for fn in imgs:
        p = os.path.join(MEDIA, str(r["resource_id"]), fn)
        if not os.path.exists(p): continue
        sz = os.path.getsize(p)
        if sz >= 2000: continue
        try:
            with Image.open(p) as im: w, h = im.size
        except Exception: continue
        if not (w < 120 and h < 60): continue
        if w < 24 or h < 25: continue  # 单符号内联
        ink = ink_ratio(p)
        rec = dict(qid=r["id"], rid=r["resource_id"], fn=fn, w=w, h=h, bytes=sz,
                   ink=round(ink, 2), stem=stem.replace("\n", " ")[:56],
                   ans=(r["answer"] or "")[:28], ana=(r["analysis"] or "")[:28])
        # 取墨迹最低（最差）那张代表
        if worst is None or ink < worst["ink"]:
            worst = rec
    if worst:
        per_q[r["id"]] = worst

dead = [x for x in per_q.values() if x["ink"] < 0.15]
weak = [x for x in per_q.values() if x["ink"] >= 0.15]
print("候选题(去重):", len(per_q))
print("  近空白/不可辨 (ink<0.15):", len(dead))
print("  低dpi勉强可辨 (ink>=0.15):", len(weak))

os.makedirs(r"E:\jin\netclass\data\export", exist_ok=True)
with open(r"E:\jin\netclass\data\export\d517_tiny_formula_final.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["qid", "rid", "fn", "w", "h", "bytes", "ink", "tier", "stem", "ans"])
    for x in dead:
        w.writerow([x["qid"], x["rid"], x["fn"], x["w"], x["h"], x["bytes"], x["ink"], "dead", x["stem"], x["ans"]])
    for x in weak:
        w.writerow([x["qid"], x["rid"], x["fn"], x["w"], x["h"], x["bytes"], x["ink"], "weak", x["stem"], x["ans"]])

print("\n--- 近空白死图抽样 15 ---")
for x in dead[:15]:
    print("#%d rid=%s %s %dx%d ink=%.2f | %s" % (x["qid"], x["rid"], x["fn"], x["w"], x["h"], x["ink"], x["stem"][:40]))
con.close()
