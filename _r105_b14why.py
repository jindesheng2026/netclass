# -*- coding: utf-8 -*-
import csv, os, collections, sqlite3, re
EXP=r'E:\jin\netclass\data\export'
rows=list(csv.DictReader(open(os.path.join(EXP,'_r105_B14复核_20261216.csv'),encoding='utf-8-sig')))
pool=[r for r in rows if r['在池']=='是' and r['判定']=='真断头']
why=collections.Counter(r['原因'] for r in pool)
print('在池真断头',len(pool))
for k,n in why.most_common(): print(' ',k,n)
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
print('\n样例:')
for r in pool[:10]:
    q=r['题目id']; rr=con.execute("SELECT stem,analysis FROM questions WHERE id=?",(q,)).fetchone()
    t=(rr['stem'] or '')+'\n'+(rr['analysis'] or '')
    mo=re.findall(r'【IMG:[^】]*',t)
    print(f"#{q} {r['原因']} 未闭合串: {mo[-1][:40] if mo else ''}")
con.close()
