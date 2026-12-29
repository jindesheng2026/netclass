# -*- coding: utf-8 -*-
import csv, os, sqlite3, re, json
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_在池病害总台账_新口径_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
def peek(bucket, gbl, n=6):
    ids=[r['题目id'] for r in rows if r['桶码']==bucket and r['年级']==gbl][:n]
    print(f'\n===== {gbl} {bucket} =====')
    for q in ids:
        r=con.execute("SELECT id,stem,options,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
        if not r: continue
        print(f"\n#{q} ans=[{r['answer']}]")
        print('  stem:',re.sub(r'\s+',' ',r['stem'] or '')[:80])
        print('  images:',(r['images'] or '')[:60])
for b in ['B16_答案整图','B21_答案为标签无结论','B14_IMG标记断头','B01_空题干']:
    peek(b,'七年级')
con.close()
