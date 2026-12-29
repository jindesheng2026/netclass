# -*- coding: utf-8 -*-
import csv, os, sqlite3, json
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
BAD=set('ìíîïÄÅ£³�')
def show(bk, n=4):
    sub=[r for r in rows if r['桶']==bk][:n]
    print(f'\n===== {bk} =====')
    for r in sub:
        d=con.execute("SELECT stem,answer FROM questions WHERE id=?",(r['题目id'],)).fetchone()
        print(f"#{r['题目id']} ans={d['answer'][:24]!r}")
        print('  题干:',(d['stem'] or '')[:65])
for b in ['B13','B20','B21']:
    show(b)
con.close()
