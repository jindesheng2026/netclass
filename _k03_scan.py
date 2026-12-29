# -*- coding: utf-8 -*-
"""D444 扫描：表格拍平 + 图夹在数字中间"""
import re
import sqlite3

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

PIPE = re.compile(u'[|｜]')
NUMGAP = re.compile(u'([0-9A-Za-z])[ \\u3000]*【IMG:[^】]*】[ \\u3000]*([0-9A-Za-z])')

rows = cur.execute("select id,stem,resource_id,pickable,qtype from questions where stem like '%|%' or stem like '%【IMG:%'").fetchall()
print('待查', len(rows))
pipe, gap = [], []
for r in rows:
    s = r['stem'] or ''
    n = len(PIPE.findall(s))
    if n >= 2:
        pipe.append((r['id'], r['resource_id'], r['pickable'], n, s))
    if NUMGAP.search(s):
        gap.append((r['id'], r['resource_id'], r['pickable'], s))
print('表格拍平（stem 含 ≥2 个竖线）：', len(pipe), '题，在池', sum(1 for x in pipe if x[2] == 1))
print('图夹在数字/字母中间：', len(gap), '题，在池', sum(1 for x in gap if x[2] == 1))
for x in pipe[:6]:
    print('  PIPE #%s pipe=%d %r' % (x[0], x[3], x[4][:110]))
for x in gap[:8]:
    m = NUMGAP.search(x[3])
    print('  GAP  #%s %r' % (x[0], x[3][max(0, m.start() - 25):m.end() + 25]))
con.close()
