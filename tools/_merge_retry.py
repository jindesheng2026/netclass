# -*- coding: utf-8 -*-
"""合并 695 卷重试明细（单连接，避免逐行开连接被写锁拖住）。"""
import csv
import os
import sqlite3
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"E:\jin\netclass"
os.chdir(ROOT)

scan = {}
for x in csv.DictReader(open(os.path.join(ROOT, 'data', 'export', 'failed_scan.csv'), encoding='utf-8-sig')):
    scan[int(x['rid'])] = x['kind']

res = {}
for f in ('_failed_ev.csv', 'failed_retry_all.csv'):
    for x in csv.DictReader(open(os.path.join(ROOT, 'data', 'export', f), encoding='utf-8-sig')):
        res[int(x['rid'])] = x

conn = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=30)
conn.execute('PRAGMA busy_timeout=30000')
meta = {}
for rid, name, ext, st, qc, ac, msg in conn.execute(
        "SELECT id,name,ext,parse_status,question_count,answer_count,parse_msg FROM resources"):
    meta[rid] = (name, ext, st, qc or 0, ac or 0, msg or '')
pk = dict(conn.execute("SELECT resource_id, COUNT(*) FROM questions WHERE pickable=1 GROUP BY resource_id"))
conn.close()

rows = sorted(set(scan) | set(res))
out = []
for rid in rows:
    name, ext, st, qc, ac, msg = meta.get(rid, ('', '', '', 0, 0, ''))
    x = res.get(rid, {})
    out.append({'rid': rid, '名称': (name or '')[:60], '分型': scan.get(rid, ''), '扩展名': ext,
                '原题数': x.get('原题数', ''), '现题数': qc, '现状态': st, '有答案': ac,
                '可抽': pk.get(rid, 0), '结论': x.get('结论', ''), '说明': msg[:70]})

p = os.path.join(ROOT, 'data', 'export', 'failed_重试明细_695卷.csv')
with open(p, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
from collections import Counter
print('写出 %d 行 -> %s' % (len(out), p))
print(dict(Counter(x['现状态'] for x in out)))
print('可抽题合计', sum(x['可抽'] for x in out))
