# -*- coding: utf-8 -*-
"""44 题：用像素内容比对（png 缩放到原卷位图尺寸后算 MAE）定唯一匹配，再按 x 排序"""
import sys, os, json, re, csv, io
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz
from PIL import Image
import numpy as np

OUT = r"E:\jin\netclass\data\export"
MEDIA = r"E:\jin\netclass\data\media"
XRE = re.compile(r"【IMG:([^】]+)】")

rows = list(csv.reader(open(os.path.join(OUT, "选项图堆题干_候选_20261214.csv"), encoding="utf-8-sig")))[1:]
with4 = [r for r in rows if r[4] == "4"]
print("44 题清单:", len(with4))


def load_png(rid, fn):
    p = os.path.join(MEDIA, str(rid), fn)
    try:
        return Image.open(p).convert("L")
    except Exception:
        return None


def mae(a, b):
    """a,b: PIL L 图，缩放到同尺寸后算平均绝对误差"""
    w, h = b.size
    a2 = a.resize((w, h), Image.BILINEAR)
    x = np.asarray(a2, dtype=np.float32)
    y = np.asarray(b, dtype=np.float32)
    return float(np.mean(np.abs(x - y)))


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
            rec["note"] = "文件名非 p_页_序"; res.append(rec); continue
        page_no = int(m.group(1))
        doc = fitz.open(path)
        if page_no > doc.page_count:
            rec["note"] = "页号越界(%d)" % doc.page_count; doc.close(); res.append(rec); continue
        pg = doc[page_no - 1]
        infos = pg.get_image_info(xrefs=True)
        # 取本页所有位图
        blocks = []
        for j, z in enumerate(infos):
            try:
                px = doc.extract_image(z["xref"])
            except Exception:
                continue
            try:
                im = Image.open(io.BytesIO(px["image"])).convert("L")
            except Exception:
                continue
            blocks.append((j, im, z["bbox"]))
        if not blocks:
            rec["note"] = "本页无位图"; doc.close(); res.append(rec); continue
        score = np.full((4, len(blocks)), 1e9, dtype=np.float64)
        for i, fn in enumerate(imgs):
            pim = load_png(rid, fn)
            if pim is None: continue
            for bi, (j, bim, bb) in enumerate(blocks):
                score[i, bi] = mae(pim, bim)
        # 贪心唯一分配（4×N 很小）
        pairs = []
        used = set(); cs = score.copy()
        for _ in range(4):
            ii, bi = np.unravel_index(np.argmin(cs), cs.shape)
            if cs[ii, bi] > 1e8: break
            pairs.append((int(ii), int(bi), float(cs[ii, bi])))
            cs[ii, :] = 1e9; cs[:, bi] = 1e9
        if len(pairs) != 4:
            rec["note"] = "分配不足 %d" % len(pairs); doc.close(); res.append(rec); continue
        worst = max(p[2] for p in pairs)
        rec["mae"] = [round(p[2], 1) for p in pairs]
        if worst > 12:    # 灰度 0-255，MAE<12 视为同一图
            rec["note"] = "内容不符 %s" % rec["mae"]; doc.close(); res.append(rec); continue
        order = []
        for i, bi, d in pairs:
            order.append((blocks[bi][2][0], i))
        order.sort(key=lambda t: t[0])
        rec["order"] = [p[1] for p in order]
        rec["xs"] = [round(p[0], 1) for p in order]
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
print("\n顺序已对:", len(good) - len(need), "   需重排:", len(need))
for g in good[:10]:
    print("#%-8s xs=%-26s order=%s mae=%s" % (g["qid"], g["xs"], g["order"], g.get("mae")))
