# -*- coding: utf-8 -*-
"""D443 扫描 v3：A 精确口径 + B 按卷统计"""
import json
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

MARK = re.compile(u'^[ \\u3000]*[ABCD][．.、]')
TAILP = re.compile(u'（[ \\u3000]*【IMG:[^】]*】[ \\u3000]*$')

rows = cur.execute("select id,stem,options,answer,resource_id,pickable from questions where qtype='choice'").fetchall()
A = []
for r in rows:
    stem = r['stem'] or ''
    if not TAILP.search(stem):
        continue
    try:
        opts = json.loads(r['options'] or '[]')
    except Exception:
        continue
    if len(opts) < 4 or MARK.match(opts[0] or ''):
        continue
    if not re.search(u'[\\u4e00-\\u9fff]', opts[0] or ''):
        continue
    A.append((r['id'], r['resource_id'], r['pickable'], stem, opts))
print('A 精确（题干以「（+图」结尾且首项续句）：', len(A), '题，在池', sum(1 for x in A if x[2] == 1))
for x in A:
    print('  #%s rid=%s pick=%s\n    stem_tail=%r\n    o0=%r ans=%r' % (x[0], x[1], x[2], x[3][-60:], x[4][0][:60], x[4]))

# B：某卷（华师版知识梳理）根式丢失
BR = re.compile(u'(?<![0-9])[0-9][ \\u3000][1-9](?![0-9])')
for rid in (736073,):
    qs = cur.execute("select id,stem,options from questions where resource_id=?", (rid,)).fetchall()
    hit = 0
    for q in qs:
        s = q['stem'] or ''
        o = q['options'] or ''
        if BR.search(s) or BR.search(o):
            hit += 1
    print('\nrid=%s 共 %d 题，签名命中 %d' % (rid, len(qs), hit))
    for q in qs[:6]:
        print('   #%s %r' % (q['id'], (q['stem'] or '')[:80]))

ser = cur.execute("select id,name from resources where name like '%易错题%' or name like '%知识梳理%'").fetchall()
print('\n同类卷（易错题/知识梳理）', len(ser))
con.close()
