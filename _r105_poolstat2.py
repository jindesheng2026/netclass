# -*- coding: utf-8 -*-
import csv, os, sqlite3, collections
EXP=r'E:\jin\netclass\data\export'
rows=[r for r in csv.DictReader(open(os.path.join(EXP,'_r105_跨年级回源主清单_v2_20261216.csv'),encoding='utf-8-sig')) if r['资源id']=='739533']
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
cnt=collections.Counter()
for r in rows:
    d=con.execute("SELECT has_answer,pickable,is_final,opts_bad,cond_bad,txt_bad FROM questions WHERE id=?",(r['题目id'],)).fetchone()
    pool = d['has_answer']==1 and d['pickable']==1 and d['is_final']==1 and (d['opts_bad'] or 0)==0
    cnt['在池' if pool else '非在池']+=1
print(dict(cnt))
con.close()
