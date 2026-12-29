# -*- coding: utf-8 -*-
u"""按相似度回滚 FX 改写：avg<0.5 的卷恢复改前题干/选项/图/答案"""
import sqlite3, sys, json, re, csv, argparse
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
c = sqlite3.connect(r'data\app.db', timeout=300)
c.row_factory = sqlite3.Row
p = r'data\export\FX_错位检测_20261212.csv'
bad = []
with open(p, encoding='utf-8-sig') as f:
    rd = csv.reader(f)
    next(rd)
    for rid, avg, low, n in rd:
        if float(avg) < 0.5:
            bad.append(int(rid))
print(u'待回滚卷 %d' % len(bad))
F = ['stem', 'options', 'answer', 'analysis', 'images', 'has_answer', 'opts_bad', 'cond_bad']
cnt = 0
for rid in bad:
    for r in c.execute("SELECT qid,payload FROM _fx_bak_20261212 WHERE rid=?", (rid,)):
        d = json.loads(r['payload'])
        kv = [(k, d.get(k)) for k in F if k in d]
        if not kv:
            continue
        sql = 'UPDATE questions SET ' + ','.join('%s=?' % k for k, _ in kv) + ' WHERE id=?'
        if a.apply:
            c.execute(sql, [v for _, v in kv] + [r['qid']])
        cnt += 1
if a.apply:
    c.commit()
print(u'恢复题数 %d（%s）' % (cnt, u'已写库' if a.apply else u'dry run'))
if a.apply:
    print(u'全库在池:', c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0])
