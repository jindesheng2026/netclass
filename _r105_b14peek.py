# -*- coding: utf-8 -*-
import csv, os, sqlite3
EXP=r'E:\jin\netclass\data\export'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')) if r['桶']=='B14']
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for r in rows[:6]:
    d=con.execute("SELECT stem,analysis,answer FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    print(f"\n#{r['题目id']} ans={d['answer'][:20]!r}")
    print('  题干:',(d['stem'] or '')[:60])
    print('  解析尾:',(d['analysis'] or '')[-50:])
con.close()
