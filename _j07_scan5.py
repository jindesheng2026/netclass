# -*- coding: utf-8 -*-
"""D443 扫描 v5：A 交点口径 · B 选项「2 5」窄口径"""
import json
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

TAILP = re.compile(u'（[ \\u3000]*【IMG:[^】]*】[ \\u3000]*$')
ASK = re.compile(u'（[ \\u3000]*）|\\([ \\u3000]*\\)')
MARK = re.compile(u'^[ \\u3000]*[ABCD][．.、]')

rows = cur.execute("select id,stem,options,answer,resource_id,pickable from questions where qtype='choice'").fetchall()
A = []
for r in rows:
    stem = r['stem'] or ''
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        continue
    if len(opts) < 4:
        continue
    o0 = opts[0] or ''
    if TAILP.search(stem) and ASK.search(o0) and len(o0) > 20:
        A.append((r['id'], r['resource_id'], r['pickable'], stem, opts, r['answer']))
print('A 交点（题干「（+图」收尾 且 首项是续句带提问括号）：', len(A))
for x in A:
    print('  #%s rid=%s pick=%s\n    stem=%r\n    o0=%r ans=%r' % (x[0], x[1], x[2], x[3][-60:], x[4][0][:80], x[5]))

RAD = re.compile(u'^[−-]?[0-9]+[ \\u3000][1-9]$')
B = []
for r in rows:
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        continue
    if len(opts) != 4:
        continue
    n = sum(1 for o in opts if RAD.match((o or '').strip()))
    if n >= 2:
        B.append((r['id'], r['resource_id'], r['pickable'], opts, r['stem']))
print('\nB 选项呈 2√5 形态（≥2 项命中）：', len(B), '题，在池', sum(1 for x in B if x[2] == 1), '涉及卷', len(set(x[1] for x in B)))
for x in B[:6]:
    print('  #%s rid=%s %r | %r' % (x[0], x[1], x[3], (x[4] or '')[:70]))
con.close()
