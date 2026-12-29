# -*- coding: utf-8 -*-
"""折叠族实测：PDF 卷能否按题干定位到题块内的图（只探不写库）"""
import sys, os, re
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz

Q = ("select q.id,q.resource_id,q.seq,q.stem,r.path,r.name from questions q join resources r on r.id=q.resource_id "
     "where q.pickable=1 and q.stem not like '%【IMG:%' "
     "and (q.stem like '%折叠%' or q.stem like '%纸片%' or q.stem like '%对折%' or q.stem like '%翻折%') "
     "and r.subject='数学' and r.stage='初中' and length(q.stem)>25 and r.path like '%.pdf' limit 6")
rows = db.qall(Q)
CJK = re.compile(r"[\u4e00-\u9fff]")

for r in rows:
    path = r["path"]
    stem = r["stem"] or ""
    print("\n=== #%s rid=%s seq=%s" % (r["id"], r["resource_id"], r["seq"]))
    print("   题干:", stem[:70].replace("\n", " "))
    if not os.path.exists(path):
        print("   原卷不在:", path); continue
    doc = fitz.open(path)
    # 用题干里最长的一段汉字串做锚点
    frags = ["".join(m) for m in re.findall(r"[\u4e00-\u9fff]{6,}", stem)]
    hits = []
    for pno in range(min(len(doc), 40)):
        page = doc[pno]
        for fr in frags[:3]:
            rects = page.search_for(fr[:12])
            if rects:
                hits.append((pno, fr[:12], rects[0]))
                break
        if hits:
            break
    if not hits:
        print("   定位失败（文本层没找到题干汉字段）"); doc.close(); continue
    pno, fr, rect = hits[0]
    page = doc[pno]
    band = fitz.Rect(rect.x0 - 2, rect.y0 - 6, page.rect.x1 - 20, rect.y1 + 210)
    imgs = [i for i in page.get_image_info(xrefs=True) if fitz.Rect(i["bbox"]).intersects(band)]
    print("   页 %d 锚点 y=%.0f「%s」同页图 %d 张，带内 %d 张"
          % (pno + 1, rect.y0, fr, len(page.get_image_info()), len(imgs)))
    for i in imgs[:3]:
        b = fitz.Rect(i["bbox"])
        print("      图 %dx%d bbox=%s" % (i["width"], i["height"], tuple(round(x) for x in i["bbox"])))
    doc.close()
