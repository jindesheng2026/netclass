# -*- coding: utf-8 -*-
import csv, os, sqlite3
EXP=r'E:\jin\netclass\data\export'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')) if r['资源id']=='739533']
print('rid739533 题',len(rows))
print('源卷:',rows[0]['源卷路径'],'|',rows[0]['源卷名'])
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
for r in rows[:12]:
    d=con.execute("SELECT seq,qtype,stem,answer,analysis FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    print(f"\n#{r['题目id']} seq={d['seq']} {d['qtype']} ans=[{d['answer']}]")
    print('  题干:',(d['stem'] or '')[:70])
con.close()
