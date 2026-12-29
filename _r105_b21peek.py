# -*- coding: utf-8 -*-
import csv, os, sqlite3, re
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_在池病害总台账_新口径_20261216.csv'),encoding='utf-8-sig')))
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
ids=[r['题目id'] for r in rows if r['桶码']=='B21_答案为标签无结论' and r['年级']=='七年级']
print('七年级 B21',len(ids))
PAT=re.compile(r'(故答案为|答案为|解得|所以|因此|则)\s*[:：]?\s*([^\n。；;]{1,30})')
hit=0
for q in ids:
    r=con.execute("SELECT answer,analysis FROM questions WHERE id=?",(q,)).fetchone()
    if not r: continue
    m=PAT.search(r['analysis'] or '')
    concl=m.group(2).strip() if m else ''
    if concl: hit+=1
    print(f"\n#{q} ans=[{r['answer']}] 结论=[{concl}]")
    if hit<=8: print('  ana:',re.sub(r'\s+',' ',r['analysis'] or '')[:110])
print('\n解析含结论',hit,'/',len(ids))
con.close()
