# -*- coding: utf-8 -*-
"""R09 闸门自检：名单 23 条应全命中；随机 5000 条在池题应基本不命中"""
import sqlite3, sys, csv, random
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import issue_gate as IG
con = sqlite3.connect(r'E:\jin\netclass\data\app.db')
rows = list(csv.DictReader(open(r'E:\jin\netclass\data\export\R09_题干只剩选项_20261211.csv', encoding='utf-8-sig')))
con.row_factory = sqlite3.Row
tp = fn = 0
for r in rows:
    q = con.execute('SELECT stem FROM questions WHERE id=?', (int(r['qid']),)).fetchone()
    if not q:
        continue
    if IG.r09_stem_onlyopt(q['stem'], '', ''):
        tp += 1
    else:
        fn += 1
print('名单命中 %d / 漏判 %d' % (tp, fn))
ids = [x[0] for x in con.execute('SELECT id FROM questions WHERE pickable=1 ORDER BY RANDOM() LIMIT 5000')]
fp = 0
con2 = con
for i in ids:
    st = con2.execute('SELECT stem FROM questions WHERE id=?', (i,)).fetchone()[0]
    if IG.r09_stem_onlyopt(st, '', ''):
        fp += 1
        print('  误判样例', i, (st or '')[:50].replace('\n', ' / '))
print('随机 5000 条误判', fp)
