# -*- coding: utf-8 -*-
"""D443 扫描 v6：A 最终名单 · B 交点（选项 2√5 形态 且 题干有 a+ 5 形态）"""
import json
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

TAILP = re.compile(u'（[ \\u3000]*【IMG:[^】]*】[ \\u3000]*\\n?[ \\u3000]*$')
ASK = re.compile(u'（[ \\u3000]*）|\\([ \\u3000]*\\)')
MARK = re.compile(u'^[ \\u3000]*[ABCD][．.、]')
RAD = re.compile(u'^[−-]?[0-9]+[ \\u3000][1-9]$')
STEMR = re.compile(u'[A-Za-z+\-−][ \\u3000][1-9](?![0-9])')

rows = cur.execute("select id,stem,options,answer,resource_id,pickable from questions where qtype='choice'").fetchall()
A, B = [], []
for r in rows:
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        continue
    if len(opts) < 4:
        continue
    o0 = opts[0] or ''
    stem = r['stem'] or ''
    if TAILP.search(stem) and ASK.search(o0) and len(o0) > 20:
        A.append((r['id'], r['resource_id'], r['pickable'], stem, opts, r['answer']))
    if len(opts) == 4 and sum(1 for o in opts if RAD.match((o or '').strip())) >= 2 and STEMR.search(stem):
        B.append((r['id'], r['resource_id'], r['pickable'], opts, stem))
print('A 最终名单', len(A), '在池', sum(1 for x in A if x[2] == 1))
for x in A:
    print('  #%s rid=%s pick=%s tail=%r o0=%r' % (x[0], x[1], x[2], x[3][-45:], x[4][0][:70]))
print('\nB 交点', len(B), '在池', sum(1 for x in B if x[2] == 1), '卷', len(set(x[1] for x in B)))
for x in B[:8]:
    print('  #%s rid=%s %r | %r' % (x[0], x[1], x[3], x[4][:60]))
con.close()
