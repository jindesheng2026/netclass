# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, r"E:\jin\netclass")
import db
QIDS = [2084357, 2147843, 2147194, 2114407, 2145091, 1648137]
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in QIDS:
        t = tuple(c.execute("select q.resource_id,q.seq,r.name,r.ext,r.path from questions q join resources r on r.id=q.resource_id where q.id=?", (qid,)).fetchone())
        path = t[4]
        ex = os.path.exists(path) if path else False
        print("#%s rid=%s seq=%s  %s" % (qid, t[0], t[1], t[2]))
        print("   ext=%s exists=%s" % (t[3], ex))
        if not ex and path:
            d = os.path.dirname(path)
            b = os.path.basename(path)
            pre = b[:14]
            if os.path.isdir(d):
                cands = [f for f in os.listdir(d) if f.startswith(pre)]
                print("   前缀匹配:", cands[:3])
            else:
                print("   目录不存在:", d)
