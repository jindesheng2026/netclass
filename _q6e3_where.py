# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
import pymupdf as fitz

SEARCH = {
    2084357: [u"规定符号", u"5", u"的值为"],
    2147843: [u"下面是对整式", u"8", u"因式分解的部分过程"],
    2147194: [u"零次幂", u"2025"],
    2145091: [u"且", u"则5m"],
}
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid, keys in SEARCH.items():
        t = tuple(c.execute("select q.resource_id,q.seq,r.path,r.name from questions q join resources r on r.id=q.resource_id where q.id=?", (qid,)).fetchone())
        doc = fitz.open(t[2])
        print("=" * 90)
        print("#%s rid=%s seq=%s  %d 页  %s" % (qid, t[0], t[1], doc.page_count, t[3]))
        for pi in range(doc.page_count):
            pg = doc[pi]
            txt = pg.get_text()
            hit = [k for k in keys if k in txt]
            if len(hit) >= 2:
                print("  p%d 命中 %s" % (pi + 1, hit))
        doc.close()
