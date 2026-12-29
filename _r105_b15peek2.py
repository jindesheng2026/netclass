# -*- coding: utf-8 -*-
import csv, os, sqlite3, re
ROOT=r'E:\jin\netclass'; EXP=os.path.join(ROOT,'data','export')
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B15子类拆分_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(ROOT+r'\data\app.db'); con.row_factory=sqlite3.Row
def show(sub,n=6):
    ids=[r['题目id'] for r in rows if r['子类']==sub][:n]
    print(f'\n===== {sub} =====')
    for q in ids:
        r=con.execute("SELECT id,analysis,answer FROM questions WHERE id=?",(q,)).fetchone()
        if not r: continue
        a=re.sub(r'\s+',' ',r['analysis'] or '')
        print(f'#{q} ans={r["answer"][:12]} | {a[:150]}')
for s in ['模板误伤','整段双遍','碎片乱码','串题讲义','误报']:
    show(s)
con.close()
