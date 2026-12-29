# -*- coding: utf-8 -*-
"""选项扫描 2：按项数分布 + 选项图文件是否存在 + 本题四题逐个核"""
import os, re, sys, json, sqlite3, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
MEDIA = os.path.join(BASE, 'data', 'media')

rows = cur.execute("SELECT id, resource_id, seq, options FROM questions WHERE qtype IN ('choice','multi')").fetchall()
dist = collections.Counter()
missimg = []
for qid, rid, seq, opts in rows:
    try:
        o = json.loads(opts or '[]')
    except Exception:
        o = []
    dist[len(o)] += 1
    for i, x in enumerate(o):
        for m in re.findall(r'【IMG:([^】]+)】', x or ''):
            p = os.path.join(MEDIA, str(rid), m)
            if not os.path.exists(p):
                missimg.append((qid, rid, seq, i, m))
print('选项项数分布', dict(sorted(dist.items())))
print('选项图文件缺失题次', len(missimg))
c = collections.Counter(m[1] for m in missimg)
print('TOP 卷', c.most_common(10))
print('样例', missimg[:12])

print('\n--- 本题四题 ---')
for qid in (990085, 990088, 990090, 990093):
    o = json.loads(cur.execute("SELECT options FROM questions WHERE id=?", (qid,)).fetchone()[0] or '[]')
    chk = []
    for x in o:
        for m in re.findall(r'【IMG:([^】]+)】', x):
            chk.append((m, os.path.exists(os.path.join(MEDIA, '5909', m))))
    print(qid, '项数', len(o), '图', chk)
con.close()
