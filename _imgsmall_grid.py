# -*- coding: utf-8 -*-
"""图数×汉字数 二维分布；判断「图堆题」的真实形态"""
import os, sys, json, re, sqlite3
BASE = r"E:\jin\netclass"
conn = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
conn.execute('PRAGMA busy_timeout=300000')
HAN = re.compile(u'[\u4e00-\u9fff]')
def imgs_of(js):
    try:
        v = json.loads(js or '[]')
        return v if isinstance(v, list) else []
    except Exception:
        return []

rows = conn.execute("select id,resource_id,stem,images,options,answer from questions where pickable=1 and images not in ('[]','','null','None')").fetchall()
grid = {}
han_buckets = [0, 10, 20, 30, 50, 100, 200, 10 ** 9]
nb = [1, 2, 5, 10, 15, 20, 30, 10 ** 9]
for qid, rid, stem, js, opts, ans in rows:
    n = len(imgs_of(js))
    h = len(HAN.findall(stem or ''))
    ni = next(i for i, x in enumerate(nb[1:], 1) if n < x) if n < nb[-1] else len(nb) - 1
    hi = next(i for i, x in enumerate(han_buckets[1:], 1) if h < x)
    grid[(ni, hi)] = grid.get((ni, hi), 0) + 1

print('列=题干汉字数区间, 行=图数区间')
labs = ['0-9', '10-19', '20-29', '30-49', '50-99', '100-199', '200+']
print('%-8s' % '', ''.join('%9s' % l for l in labs))
for ni in range(1, len(nb) - 1):
    nlab = '%s' % ('%d-%d' % (nb[ni - 1], nb[ni] - 1) if nb[ni] - 1 < 10 ** 8 else '%d+' % nb[ni - 1])
    r = [grid.get((ni, hi), 0) for hi in range(1, len(han_buckets) - 1)]
    print('%-8s' % nlab, ''.join('%9d' % x for x in r), ' 合计%d' % sum(r))

# 候选：图>=10 且 汉字<30
cand = []
for qid, rid, stem, js, o, a in rows:
    n = len(imgs_of(js))
    h = len(HAN.findall(stem or ''))
    if n >= 10 and h < 30:
        cand.append((qid, rid, n, h))
print('\n候选(图>=10 且 汉字<30)', len(cand), '涉卷', len(set(c[1] for c in cand)))
print('样例:')
for c in sorted(cand, key=lambda x: -x[2])[:8]:
    print('  #%d 卷%d 图%d 汉字%d' % c)
