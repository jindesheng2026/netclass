# -*- coding: utf-8 -*-
"""D517-B2 全库占位白图扫描：字节≤220 或墨迹≈0 的纯白占位框（式子/图双丢失）。dry。"""
import sqlite3, os, json, csv, collections
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

con = sqlite3.connect(r"file:E:\jin\netclass\data\app.db?mode=ro", uri=True)
con.row_factory = sqlite3.Row
MEDIA = r"E:\jin\netclass\data\media"

def ink(p):
    try:
        with Image.open(p) as im:
            a = np.array(im.convert("L"))
        return float((a < 200).mean()), im.size
    except Exception:
        return 1.0, (0, 0)

ph = []
byte_fp = collections.Counter()
for r in con.execute("SELECT id,resource_id,stem,images,qtype,answer,analysis,pickable FROM questions WHERE pickable=1"):
    try: imgs = json.loads(r["images"] or "[]")
    except Exception: continue
    if not imgs: continue
    for fn in imgs:
        p = os.path.join(MEDIA, str(r["resource_id"]), fn)
        if not os.path.exists(p): continue
        sz = os.path.getsize(p)
        if sz > 220: continue
        k = sz
        byte_fp[k] += 1
        ratio, wh = ink(p)
        if ratio < 0.02:
            ph.append(dict(qid=r["id"], rid=r["resource_id"], fn=fn, bytes=sz,
                           wh=wh, ink=round(ratio, 3), qtype=r["qtype"],
                           stem=(r["stem"] or "").replace("\n", " ")[:52],
                           ans=(r["answer"] or "")[:24], ana=(r["analysis"] or "")[:24]))

print("≤220B 图字节指纹:", dict(byte_fp))
print("占位白图(ink<0.02) 题-图:", len(ph), " 涉及题:", len(set(x["qid"] for x in ph)))
by_rid = collections.Counter(x["rid"] for x in ph)
print("按卷:", dict(by_rid.most_common(15)))

os.makedirs(r"E:\jin\netclass\data\export", exist_ok=True)
with open(r"E:\jin\netclass\data\export\d517_placeholder_white.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["qid", "rid", "fn", "bytes", "w", "h", "ink", "qtype", "stem", "ans"])
    for x in ph:
        w.writerow([x["qid"], x["rid"], x["fn"], x["bytes"], x["wh"][0], x["wh"][1],
                    x["ink"], x["qtype"], x["stem"], x["ans"]])
for x in ph[:20]:
    print("#%d rid=%s %s %dB %s ink=%s | %s" % (x["qid"], x["rid"], x["fn"], x["bytes"], x["wh"], x["ink"], x["stem"][:40]))
con.close()
