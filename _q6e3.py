# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
QIDS = [2084357, 2147843, 2147194, 2114407, 2145091, 1648137]
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in QIDS:
        r = c.execute("select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,q.has_answer,q.pickable,r.name,r.ext,r.path from questions q join resources r on r.id=q.resource_id where q.id=?", (qid,)).fetchone()
        if not r:
            print("#%s 不存在" % qid); continue
        t = tuple(r)
        print("=" * 100)
        print("#%s | rid=%s seq=%s | %s" % (t[0], t[1], t[2], t[11]))
        print("  文件:", t[13])
        print("  pickable=%s has_answer=%s  images=%s" % (t[10], t[9], t[8]))
        print("  --- STEM (%d) ---" % len(t[4] or ""))
        print((t[4] or "").replace("\n", "\n  "))
        print("  --- OPTIONS ---")
        print("  " + (t[5] or "").replace("\n", "\n  "))
        print("  --- ANSWER (%d) ---" % len(t[6] or ""))
        print("  " + (t[6] or "").replace("\n", "\n  "))
        print("  --- ANALYSIS (%d) ---" % len(t[7] or ""))
        print("  " + (t[7] or "").replace("\n", "\n  "))
