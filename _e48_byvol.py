# -*- coding: utf-8 -*-
"""D436 按卷看：用户报的 5 题所在卷，逐题列题干骨架，判断是整卷公式层缺失还是个别题"""
import re
import sqlite3

DB = r"E:\jin\netclass\data\app.db"
con = sqlite3.connect(DB)
con.execute('PRAGMA busy_timeout=900000')
RIDS = [736015, 736949, 736049, 736050, 736361]
for rid in RIDS:
    res = con.execute('SELECT name,path FROM resources WHERE id=?', (rid,)).fetchone()
    rows = con.execute('SELECT id,seq,qtype,stem,answer,has_answer,pickable FROM questions WHERE resource_id=? ORDER BY seq',
                       (rid,)).fetchall()
    print('=' * 100)
    print('rid=%s 共 %d 题 | %s' % (rid, len(rows), res[0] if res else '?'))
    for id_, seq, qt, st, an, ha, pk in rows[:14]:
        s = re.sub(r'\s+', ' ', st or '')
        print('  seq%-3s #%-8s %-5s ha=%s pk=%s | %s' % (seq, id_, qt, ha, pk, s[:80]))
