# -*- coding: utf-8 -*-
"""44 题：按「png 像素 ≈ k × 原卷图片像素」唯一匹配，再按 x 坐标定 A/B/C/D
核心：库里 png 是原卷位图按统一倍率缩放裁出来的，用双轴比例一致性匹配最稳
"""
import sys, os, json, re, csv
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
from PIL import Image

OUT = r"E:\jin\netclass\data\export"
MEDIA = r"E:\jin\netclass\data\media"
XRE = re.compile(r"【IMG:([^】]+)】")

rows = list(csv.reader(open(os.path.join(OUT, "选项图堆题干_候选_20261214.csv"), encoding="utf-8-sig")))[1:]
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
        rec = dict(qid=qid, rid=rid, imgs=imgs, ok=False, note="", order=None, xs=None)
        if len(imgs) != 4:
            rec["note"] = "图数=%d" % len(imgs); res.append(rec); continue
        prow = c.execute("select path from resources where id=?", (rid,)).fetchone()
        path = prow[0] if prow else None
        if not path or not os.path.exists(path):
            rec["note"] = "原卷不存在"; res.append(rec); continue
        m = re.match(r"p\d+_p(\d+)_(\d+)\.png$", imgs[0])
        if not m:
            rec["note"] = "文件名非 p_页_序 格式"; res.append(rec); continue
        page_no = int(m.group(1))
        doc = fitz.open(path)
        if page_no > doc.page_count:
            rec["note"] = "页号越界(%d)" % doc.page_count; doc.close(); res.append(rec); continue
        pg = doc[page_no - 1]
        infos = pg.get_image_info(xrefs=True)
        cands = []
        for i, fn in enumerate(imgs):
            sz = png_size(rid, fn)
            if not sz:
                cands.append(None); continue
            pw, ph = sz
            best, bestscore = None, 1e9
            for j, z in enumerate(infos):
                try:
                    px = doc.extract_image(z["xref"])
                except Exception:
                    continue
                iw, ih = px["width"], px["height"]
                if iw <= 0 or ih <= 0: continue
                rx, ry = pw / float(iw), ph / float(ih)
                score = abs(rx - ry) + abs(rx - 1) * 0.0
                if score < bestscore:
                    bestscore, best = score, j
            cands.append((best, bestscore))
        if any(x is None for x in cands):
            rec["note"] = "png 读不到"; doc.close(); res.append(rec); continue
        used = [x[0] for x in cands]
        if len(set(used)) != 4:
            rec["note"] = "匹配不唯一 %s" % [(c[0], round(c[1], 3)) for c in cands]
            doc.close(); res.append(rec); continue
        if any(x[1] > 0.06 for x in cands):
            rec["note"] = "比例偏差过大 %s" % [(c[0], round(c[1], 3)) for c in cands]
            doc.close(); res.append(rec); continue
        pairs = [(infos[j]["bbox"][0], i) for i, (j, s) in enumerate(cands)]
        pairs.sort(key=lambda t: t[0])
        rec["order"] = [p[1] for p in pairs]
        rec["xs"] = [round(p[0], 1) for p in pairs]
        rec["ok"] = True
        doc.close()
        res.append(rec)

good = [x for x in res if x["ok"]]
bad = [x for x in res if not x["ok"]]
print("\n匹配成功:", len(good), "  失败:", len(bad))
for b in bad:
    print("  #%-8s rid=%-7s %s" % (b["qid"], b["rid"], b["note"]))
json.dump(res, open(os.path.join(OUT, "_q44_order.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
need = [g for g in good if g["order"] != [0, 1, 2, 3]]
print("\n顺序已正确(order=0123):", len(good) - len(need), "   需重排:", len(need))
for g in good[:10]:
    print("#%-8s xs=%-28s order=%s" % (g["qid"], g["xs"], g["order"]))
