# -*- coding: utf-8 -*-
"""D442 扫描：填空的答案被填进题干空位"""
import re
import sqlite3
import unicodedata

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')

IMG = re.compile(u'【IMG:[^】]*】')


def norm(v):
    v = (v or '').strip()
    v = IMG.sub('', v)
    v = unicodedata.normalize('NFKC', v)
    v = re.sub(u'[\\s　]', '', v)
    v = v.strip(u'．。.,，;；:：')
    return v


rows = cur.execute("select id,qtype,stem,answer,analysis from questions where qtype='fill' and pickable=1 "
                   "and answer is not null and answer<>'' and stem is not null").fetchall()
print('在池 fill 题', len(rows))
cand = []
for r in rows:
    a = norm(r['answer'])
    if len(a) < 1:
        continue
    stem = IMG.sub('＃', r['stem'] or '')
    s = re.sub(u'[\\s　]', '', unicodedata.normalize('NFKC', stem))
    if a not in s:
        continue
    # 出现在题干中段（不是尾部）
    tail = s[-len(a):]
    if tail == a:
        continue
    cand.append((r['id'], a, r['stem'], r['answer']))
print('候选（答案出现在题干中段）', len(cand))
for c in cand[:12]:
    print('  #%s ans=%r stem=%r' % (c[0], c[1], c[2][:120]))
con.close()
