# -*- coding: utf-8 -*-
"""D12 同源对分层：跨版本配对（可免费补答案）vs 同版本重复（解析差异）
python tools/_d12_tri.py
"""
import sqlite3, csv, re, os, collections, json, hashlib
DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export'
IMG = re.compile(r'【IMG:[^】]*】'); WS = re.compile(r'[\s\u3000]+'); NON = re.compile(r'[^\u4e00-\u9fffA-Za-z0-9]')


def fpkey(s):
    n = NON.sub('', WS.sub('', IMG.sub('', s or '')))[:120]
    return int(hashlib.md5(n.encode()).hexdigest()[:7], 16) if len(n) >= 4 else None


cls = {}
for r in csv.DictReader(open(os.path.join(OUT, 'D10_卷三分类_20261210.csv'), encoding='utf-8-sig')):
    c = r['分类']
    cls[int(r['rid'])] = ('教师版' if c.startswith('教师版') else c)

pairs = list(csv.DictReader(open(os.path.join(OUT, 'D12_同源卷对_20261210.csv'), encoding='utf-8-sig')))
print('同源对 %d' % len(pairs))
grp = collections.Counter()
for p in pairs:
    grp[(cls.get(int(p['rid_a']), '?'), cls.get(int(p['rid_b']), '?'))] += 1
for k, v in grp.most_common(12):
    print('  %-8s × %-8s %d' % (k[0], k[1], v))
same = sum(v for (a, b), v in grp.items() if a == b)
print('同版本对 %d / 跨版本对 %d' % (same, len(pairs) - same))

# 读需要回填的题
need = set()
for p in pairs:
    a, b = int(p['rid_a']), int(p['rid_b'])
    ca, cb = cls.get(a, '?'), cls.get(b, '?')
    if ca == '学生版' and cb in ('教师版', '答案册'):
        need.add((a, b))
    if cb == '学生版' and ca in ('教师版', '答案册'):
        need.add((b, a))
print('可回填方向 对 %d' % len(need))
rids = {x for k in need for x in k}

Q = collections.defaultdict(dict)
conn = sqlite3.connect(DB); cur = conn.cursor()
for rid, qid, stem, opts, ans, ana, hans in cur.execute(
        'select resource_id,id,stem,options,answer,analysis,has_answer from questions'):
    if rid in rids:
        k = fpkey(stem)
        if k:
            Q[rid][k] = (qid, (stem or '')[:60], ans or '', (ana or '')[:80], int(hans or 0))

rows = []
for a, b in need:            # a=学生版(缺), b=教师版(供)
    for k, q in Q[a].items():
        d = Q[b].get(k)
        if d and d[4] == 1 and q[4] == 0 and (d[2].strip() or d[3].strip()):
            rows.append([a, b, q[0], k, q[1], d[2].strip()[:40] or '(见解析)', d[3][:40], len(Q[a]), len(Q[b])])
print('可回填题 %d，涉及卷 %d' % (len(rows), len({r[0] for r in rows})))
wp = os.path.join(OUT, 'D12_可回填答案_20261210.csv')
with open(wp, 'w', encoding='utf-8-sig', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['rid_missing', 'rid_donor', 'qid', 'fp', '题干片段', '答案', '解析片段', 'nq_missing', 'nq_donor'])
    w.writerows(rows)
print('写出', wp)
