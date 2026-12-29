# -*- coding: utf-8 -*-
import csv, os, sqlite3, re
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B15全库分级_20261216.csv'),encoding='utf-8-sig')))
R=[r for r in rows if r['在池']=='是' and r['子类'].startswith('整段双遍') and r['重复句数']=='3'][:6]
con=sqlite3.connect(ROOT+r'\data\app.db'); con.row_factory=sqlite3.Row
for r in R:
    q=r['题目id']; rr=con.execute("SELECT analysis FROM questions WHERE id=?",(q,)).fetchone()
    a=re.sub(r'\s+',' ',rr['analysis'] or '')
    print(f"\n#{q} n={r['重复句数']} len={len(a)}\n{a[:260]}")
con.close()
