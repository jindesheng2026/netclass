# -*- coding: utf-8 -*-
u"""FX 全量错位检测：同一卷同一 seq，改前/改后题干相似度过低 → 题序错位"""
import sqlite3, sys, json, re
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db', timeout=300)
c.row_factory = sqlite3.Row
IMG = re.compile(u'【(?:IMG|FIG):[^】]+】')
WS = re.compile(r'\s+')


def grams(s):
    s = WS.sub('', IMG.sub(u'', s or u''))
    return set(s[i:i + 2] for i in range(max(0, len(s) - 1)))


def sim(a, b):
    ga, gb = grams(a), grams(b)
    if not ga or not gb:
        return 1.0
    return len(ga & gb) / float(len(ga | gb))


rids = [r[0] for r in c.execute("SELECT DISTINCT rid FROM _fx_bak_20261212").fetchall()]
sus = []
dist = []
for rid in rids:
    old = {}
    for r in c.execute("SELECT payload FROM _fx_bak_20261212 WHERE rid=? ", (rid,)):
        p = json.loads(r['payload'])
        old[p['seq']] = p.get('stem') or u''
    cur = {r[0]: r[1] for r in c.execute(
        "SELECT seq,stem FROM questions WHERE resource_id=?", (rid,))}
    ss = [sim(old[k], cur[k]) for k in old if k in cur]
    if not ss:
        continue
    avg = sum(ss) / len(ss)
    low = sum(1 for x in ss if x < 0.25)
    dist.append((rid, round(avg, 3), low, len(ss)))
    if low >= max(1, len(ss) * 0.4):
        sus.append((rid, round(avg, 3), low, len(ss)))

print(u'检测卷数 %d' % len(dist))
print(u'平均相似度分布：')
for lo, hi in ((0, .2), (.2, .35), (.35, .5), (.5, .7), (.7, 1.01)):
    n = sum(1 for d in dist if lo <= d[1] < hi)
    print(u'  %.2f-%.2f  %d 卷' % (lo, hi, n))
print(u'低相似题(seq 项)总计：%d / %d' % (sum(d[2] for d in dist), sum(d[3] for d in dist)))
print(u'\n疑似错位卷（低相似 ≥40%%）：%d 卷' % len(sus))
import csv, os
p = r'data\export\FX_错位检测_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'卷ID', u'平均相似度', u'低相似题数', u'题数'])
    for d in sorted(dist):
        w.writerow(d)
print(u'CSV -> %s' % p)
print(u'前 20 可疑：', [s[0] for s in sus[:20]])
