# -*- coding: utf-8 -*-
"""D444 扫描：表格被并成一行"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

rows = cur.execute("select id,resource_id,pickable,stem from questions where stem like '%|%'").fetchall()
one, multi = [], []
for r in rows:
    s = r['stem'] or ''
    if len(re.findall(u'[|｜]', s)) < 2:
        continue
    lines = s.split('\n')
    maxp = max(len(re.findall(u'[|｜]', l)) for l in lines)
    if maxp >= 4:
        one.append((r['id'], r['resource_id'], r['pickable'], maxp, len(lines), s))
    elif maxp >= 2:
        multi.append((r['id'], r['pickable'], s))
print('单行 ≥4 竖线（整表并成一行）', len(one), '题，在池', sum(1 for x in one if x[2] == 1))
print('单行 2–3 竖线（可能正常两行）', len(multi), '题，在池', sum(1 for x in multi if x[1] == 1))
for x in one[:8]:
    print('  #%s pipes=%d lines=%d %r' % (x[0], x[3], x[4], x[5][:120]))
con.close()
