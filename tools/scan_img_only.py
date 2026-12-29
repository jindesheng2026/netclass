# -*- coding: utf-8 -*-
r"""scan_img_only.py —— 扫描版「整页贴图」题 + 答案等于题干

A 短题干+贴图：stem 去空白后 < 60 字，且 images 非空，且所在卷 text_len 很小（扫描件）
B 答案即题干：answer 去空白后与 stem 相同，或 answer 是 stem 的连续子串且长度 >= 20
只统计，不改。
"""
import sqlite3, re, json

DB = r'E:\jin\netclass\data\app.db'
WS = re.compile(r'[\s\u3000]+')

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row

# A
rows = c.execute("""
select q.id,q.resource_id,q.seq,q.stem,q.images,r.name,r.text_len,r.subject
from questions q join resources r on r.id=q.resource_id
where q.pickable=1 and q.images is not null and q.images!='[]'
""").fetchall()
A = []
for r in rows:
    s = WS.sub('', r['stem'] or '')
    if len(s) < 60:
        A.append(r)
print('A 短题干(<60字)+贴图  %d 题 / %d 卷' % (len(A), len(set(r['resource_id'] for r in A))))
scan = [r for r in A if (r['text_len'] or 0) < 200]
print('   其中所在卷 text_len<200（扫描件）%d 题 / %d 卷' % (len(scan), len(set(r['resource_id'] for r in scan))))
for r in A[:6]:
    print('   #%d 卷%d L=%d tl=%s | %r' % (r['id'], r['resource_id'], len(WS.sub('', r['stem'] or '')),
                                          r['text_len'], (r['stem'] or '')[:60].replace('\n', ' ')))

# B
rows = c.execute("""
select q.id,q.resource_id,q.seq,q.stem,q.answer,q.qtype
from questions q
where q.pickable=1 and q.has_answer=1 and length(q.answer)>12
""").fetchall()
B = []
for r in rows:
    a = WS.sub('', r['answer'] or r['answer'] or '')
    s = WS.sub('', r['stem'] or '')
    if not a or not s:
        continue
    if a == s or (len(a) >= 20 and a in s) or (len(s) >= 20 and s in a):
        B.append(r)
print('B 答案=题干  %d 题 / %d 卷' % (len(B), len(set(r['resource_id'] for r in B))))
for r in B[:6]:
    print('   #%d 卷%d %s | ans=%r' % (r['id'], r['resource_id'], r['qtype'], (r['answer'] or '')[:60].replace('\n', ' ')))
c.close()
