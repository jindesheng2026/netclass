# -*- coding: utf-8 -*-
"""D517-B 收紧：不等式组/方程组/联立/分式 提示下的多行组小图，排除极窄单符号内联图。
导出 CSV + 抽样列代表题。dry。"""
import sqlite3, os, json, csv, collections
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
MEDIA = r"E:\jin\netclass\data\media"
MULTI = ["不等式组", "方程组", "联立", "解方程组"]
FRAC = ["分式"]

rows_out = []
for r in con.execute("SELECT id,resource_id,stem,images,qtype,answer,analysis FROM questions WHERE pickable=1"):
    try:
        imgs = json.loads(r["images"] or "[]")
    except Exception:
        continue
    if not imgs: continue
    stem = r["stem"] or ""
    multi = any(k in stem for k in MULTI)
    if not multi: continue
    for fn in imgs:
        p = os.path.join(MEDIA, str(r["resource_id"]), fn)
        if not os.path.exists(p): continue
        sz = os.path.getsize(p)
        if sz >= 2000: continue
        try:
            with Image.open(p) as im: w, h = im.size
        except Exception: continue
        if not (w < 120 and h < 60): continue
        ratio = w / float(h or 1)
        # 排除极窄单符号内联图（宽<24 或 高<25）；多行组图留 0.6~2.4 比例
        lone = (w < 24 or h < 25)
        rows_out.append({"qid": r["id"], "rid": r["resource_id"], "fn": fn, "w": w, "h": h,
                          "bytes": sz, "ratio": round(ratio, 2), "lone": lone,
                          "stem": stem.replace("\n", " ")[:60], "ans": (r["answer"] or "")[:30]})

cand = [x for x in rows_out if not x["lone"]]
print("多行提示 tiny 图:", len(rows_out), " 收紧后多行组候选:", len(cand))
print("候选宽高比分布:", dict(collections.Counter("%.1f" % x["ratio"] for x in cand)))

os.makedirs(r"E:\jin\netclass\data\export", exist_ok=True)
with open(r"E:\jin\netclass\data\export\d517_tiny_formula.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["qid", "rid", "fn", "w", "h", "bytes", "ratio", "lone", "stem", "ans"])
    for x in sorted(rows_out, key=lambda z: (z["lone"], z["w"])):
        w.writerow([x["qid"], x["rid"], x["fn"], x["w"], x["h"], x["bytes"], x["ratio"],
                    x["lone"], x["stem"], x["ans"]])

import random
random.seed(3)
for x in random.sample(cand, min(20, len(cand))):
    print("-" * 70)
    print("#%d rid=%s %s %dx%d %dB r=%.2f" % (x["qid"], x["rid"], x["fn"], x["w"], x["h"], x["bytes"], x["ratio"]))
    print("   ", x["stem"])
con.close()
