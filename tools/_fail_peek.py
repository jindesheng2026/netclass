# -*- coding: utf-8 -*-
"""4 卷有答案的小卷：把题面/答案打出来过一眼，确认不是残片再入库"""
import os, sys, sqlite3, json
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import parser as P
import db

conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
for rid in (11583, 34708, 41678, 46588):
    r = dict(conn.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone())
    status, qs, msg, quality = P.parse_resource(r)
    print("=" * 70)
    print("卷 %s %s | %s | 质量 %s" % (rid, r['subject'], (r['name'] or '')[:40], quality))
    for q in qs:
        print("  题%s [%s] 题干: %s" % (q['seq'], q['qtype'], (q['stem'] or '')[:90].replace('\n', ' ')))
        print("        选项: %s" % str(q.get('options'))[:100])
        print("        答案: %s | 解析: %s" % ((q.get('answer') or '')[:60], (q.get('analysis') or '')[:50].replace('\n', ' ')))
