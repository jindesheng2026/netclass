# -*- coding: utf-8 -*-
"""影子重解析：直接调 parser.parse_resource，看能补回多少答案（不写库）"""
import sqlite3, sys, os, time
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import parser as P

c = sqlite3.connect(r"data\app.db")
c.row_factory = sqlite3.Row
ids = [int(x) for x in sys.argv[1:]] or [707, 708, 735, 1036, 1091, 1580, 1789]
for rid in ids:
    r = dict(c.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone())
    t = time.time()
    try:
        status, qs, msg, quality = P.parse_resource(r)
    except Exception as e:
        print("#%-8s ERR %r" % (rid, e)); continue
    ans = sum(1 for q in qs if q.get('has_answer'))
    print("#%-8s %-8s 题%3d 答案%3d  %5.1fs  %s | %s" % (rid, status, len(qs), ans, time.time() - t, (msg or '')[:36], r['name'][:30]))
