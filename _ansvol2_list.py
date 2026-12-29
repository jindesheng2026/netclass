# -*- coding: utf-8 -*-
"""从备份表重建「处置清单」：哪些卷被判答案卷/混合卷、出了多少题"""
import sqlite3, csv, sys
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
names = dict(c.execute('SELECT id,name FROM resources').fetchall())
isak = {r['id'] for r in c.execute('SELECT id FROM resources WHERE is_answer_key=1')}
rows = c.execute("SELECT rid, COUNT(*) n_out FROM _ansvol2_bak_20261212 GROUP BY rid").fetchall()
p = r'data\export\答案卷补漏_处置清单_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow([u'卷ID', u'卷名', u'出池题数', u'处理'])
    for r in rows:
        kind = (u'整卷判答案卷（标 is_answer_key=1）' if r['rid'] in isak
                else u'混合卷：答案段题出池')
        w.writerow([r['rid'], names.get(r['rid'], ''), r['n_out'], kind])
print(p, '卷数', len(rows), '出池题', sum(r['n_out'] for r in rows))
