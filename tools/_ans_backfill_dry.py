# -*- coding: utf-8 -*-
"""dry-run：解析出的答案能不能按题干对回库内旧题（不动题号、不写库）"""
import sqlite3, sys, os, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import parser as P
import answer_carry

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
ids = [int(x) for x in sys.argv[1:]] or [29253, 11361, 20039, 21584, 9788]
for rid in ids:
    r = dict(c.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone())
    old_q = c.execute("SELECT COUNT(*), SUM(CASE WHEN has_answer=1 THEN 1 ELSE 0 END) FROM questions WHERE resource_id=?", (rid,)).fetchone()
    t = time.time()
    try:
        status, qs, msg, quality = P.parse_resource(r)
    except Exception as e:
        print("#%s ERR %r" % (rid, e)); continue
    idx = answer_carry.index(qs)
    n, hit = answer_carry.backfill_conn(c, rid, idx, dry=True)
    new_ans = sum(1 for q in qs if q.get('has_answer'))
    print("#%-7s %-4s 库内题%3d(答案%s)  新解析题%3d 答案%3d  → 可回填%3d  %.1fs  %s"
          % (rid, r['subject'], old_q[0] or 0, old_q[1] or 0, len(qs), new_ans, n, time.time() - t, r['name'][:26]))
