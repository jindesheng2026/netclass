# -*- coding: utf-8 -*-
"""44 题：回原卷取 4 个图块 bbox，按 x 排序，与库里 png 尺寸匹配"""
import sys, os, json, re, csv
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
from PIL import Image

OUT = r"E:\jin\netclass\data\export"
MEDIA = r"E:\jin\netclass\data\media"

rows = list(csv.reader(open(os.path.join(OUT, "选项图堆题干_候选_20261214.csv"), encoding="utf-8-sig")))[1:]
XRE = re.compile(r"【IMG:([^】]+)】")
with4 = [r for r in rows if r[4] == "4"]
print("44 题清单:", len(with4))


def png_size(rid, fn):
    p = os.path.join(MEDIA, str(rid), fn)
    try:
        with Image.open(p) as im:
            return im.size
    except Exception:
        return None


res = []
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for r0 in with4:
        qid, rid = int(r0[0]), int(r0[1])
        imgs = XRE.findall(r0[5])
        r = dict(qid=qid, rid=rid, imgs=imgs, ok=False, note="")
        if len(imgs) != 4:
            r["note"] = "图数=%d" % len(imgs); res.append(r); continue
        row = c.execute("select path from resources where id=?", (rid,)).fetchone()
        path = row[0] if row else None
        if not path or not os.path.exists(path):
            r["note"] = "原卷不存在"; res.append(r); continue
        m = re.match(r"p\d+_p(\d+)_(\d+)\.png$", imgs[0])
        if not m:
            r["note"] = "文件名无页号"; res.append(r); continue
        page_no = int(m.group(1))
        doc = fitz.open(path)
        if page_no > doc.page_count:
            r["note"] = "页号越界(%d)" % doc.page_count; doc.close(); res.append(r); continue
        pg = doc[page_no - 1]
        boxes = [(z["bbox"][0], z["bbox"][1], z["bbox"][2], z["bbox"][3]) for z in pg.get_image_info(xrefs=True)]
        sizes = [png_size(rid, fn) for fn in imgs]
        r["boxes"] = [[round(b[0], 1), round(b[1], 1), round(b[2], 1), round(b[3], 1)] for b in boxes]
        r["png"] = sizes
        if any(s is None for s in sizes):
            r["note"] = "png 读不到"; doc.close(); res.append(r); continue
        cand = []
        for i, sz in enumerate(sizes):
            pw, ph = sz
            best, bestd = None, 1e9
            for j, b in enumerate(boxes):
                bw, bh = b[2] - b[0], b[3] - b[1]
                if bh <= 0: continue
                d = abs((pw / float(ph)) - (bw / float(bh)))
                if d < bestd:
                    bestd, best = d, j
            cand.append((i, best, bestd))
        used = set(x[1] for x in cand)
        if len(used) != 4 or any(x[2] > 0.35 for x in cand):
            r["note"] = "尺寸匹配失败 %s" % [(x[0], x[1], round(x[2], 2)) for x in cand]
            doc.close(); res.append(r); continue
        pairs = [(boxes[b][0], i, b) for i, b, d in cand]
        pairs.sort(key=lambda t: t[0])
        r["order"] = [p[1] for p in pairs]
        r["xs"] = [round(p[0], 1) for p in pairs]
        r["ok"] = True
        doc.close()
        res.append(r)

good = [x for x in res if x["ok"]]
bad = [x for x in res if not x["ok"]]
print("\n匹配成功:", len(good), "  失败:", len(bad))
for b in bad[:20]:
    print("  #%-8s rid=%-7s %s" % (b["qid"], b["rid"], b["note"]))
json.dump(res, open(os.path.join(OUT, "_q44_order.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n样本:")
for g in good[:8]:
    changed = g["order"] != [0, 1, 2, 3]
    print("#%-8s xs=%s order=%s 需重排=%s" % (g["qid"], g["xs"], g["order"], changed))
print("\n需重排的:", sum(1 for g in good if g["order"] != [0, 1, 2, 3]))
