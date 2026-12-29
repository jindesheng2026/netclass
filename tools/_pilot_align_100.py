# -*- coding: utf-8 -*-
"""100 卷分诊：库里题数 vs 原卷题号锚点数，判「题号对齐 / 错位 / 题干压平」"""
import os, re, json, sqlite3, sys, random, time
import pymupdf

sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
DB = r'E:\jin\netclass\data\app.db'
OUT = r'E:\jin\netclass\data\export\D259_题号对齐_100卷抽样.csv'

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
rows = list(con.execute("""
    SELECT r.id, r.name, r.path, COUNT(q.id) n_db
    FROM resources r JOIN questions q ON q.resource_id=r.id
    WHERE r.subject LIKE '%数学%' AND r.parse_status='parsed' AND r.ext='.pdf'
    GROUP BY r.id HAVING n_db>=100 ORDER BY r.id
"""))
print('候选数学卷（题数>=100）: %d' % len(rows))
random.seed(20261208)
samp = random.sample(rows, min(100, len(rows)))

NUM_RE = re.compile(r'^\d{2,4}[、.．]$')
GLUE_RE = re.compile(r'\d\.\d{1,2}\d\.\d')

def anchors(path):
    """卷面题号锚点：左侧 x<150、形如 668、 的词；返回 (个数, 题号集合)"""
    doc = pymupdf.open(path)
    seen = set()
    n = 0
    try:
        for pg in doc:
            for w in pg.get_text('words'):
                if w[0] < 150 and NUM_RE.match(w[4].strip()):
                    n += 1
                    seen.add(int(re.sub(r'[、.．]', '', w[4])))
    finally:
        doc.close()
    return n, len(seen)

out = []
t0 = time.time()
for i, r in enumerate(samp, 1):
    qs = list(con.execute('SELECT seq, stem FROM questions WHERE resource_id=?', (r['id'],)))
    stems = [(q['stem'] or '').strip() for q in qs]
    dup = len(stems) - len(set(stems))
    glue = sum(1 for s in stems if GLUE_RE.search(s))
    try:
        n_a, n_u = anchors(r['path'])
    except Exception as e:
        n_a, n_u = -1, -1
    diff = (r['n_db'] - n_u) if n_u > 0 else None
    verdict = ''
    if diff is None:
        verdict = 'PDF读不了'
    elif abs(diff) <= 2:
        verdict = '对齐' if glue <= max(2, len(stems) * 0.02) else '对齐·有压平'
    else:
        verdict = '错位' if diff > 0 else '缺题'
    out.append(dict(rid=r['id'], name=r['name'], n_db=r['n_db'], n_anchor=n_a,
                    n_uniq=n_u, diff=diff, dup=dup, glue=glue, verdict=verdict))
    print('%3d/%d  %-6s 库%4d 锚%4d 差%+5s 重复%3d 粘连%3d  %s' % (
        i, len(samp), r['id'], r['n_db'], n_a,
        '-' if diff is None else '%+d' % diff, dup, glue, verdict))

import csv
with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader(); w.writerows(out)

from collections import Counter
c = Counter(x['verdict'] for x in out)
print('\n=== 汇总（%d 卷，%.0fs）===' % (len(out), time.time() - t0))
for k, v in c.most_common():
    print('  %-10s %3d 卷  %.1f%%' % (k, v, v * 100.0 / len(out)))
print('CSV ->', OUT)
