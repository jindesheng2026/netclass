# -*- coding: utf-8 -*-
import sys, os
import pymupdf as fitz
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for rid in (742728, 742964):
        r = c.execute("select id,path,name from resources where id=?", (rid,)).fetchone()
        print("\n===", rid, tuple(r)[2])
        t = tuple(r)[1]
        d = os.path.dirname(t); b = os.path.basename(t)
        if not os.path.exists(t):
            cand = [x for x in os.listdir(d) if x.startswith(b[:14])]
            print("  路径不符，候选:", cand[:3])
            t = os.path.join(d, cand[0]) if cand else None
        if not t: continue
        doc = fitz.open(t)
        print("  实际:", os.path.basename(t), "| 页数", doc.page_count)
        keys = ["初步感知", "类比探究", "拓展应用"] if rid == 742728 else ["2x", "2y"]
        for pno in range(doc.page_count):
            txt = doc[pno].get_text()
            for k in keys:
                if k in txt:
                    print("  p%d 命中 %r" % (pno + 1, k))
                    break
        doc.close()
