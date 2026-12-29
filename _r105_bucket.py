# -*- coding: utf-8 -*-
import csv, os, collections, sqlite3
EXP=r'E:\jin\netclass\data\export'
fp=os.path.join(EXP,'_r105_全学科在池病害清单_20261216.csv')
rows=list(csv.DictReader(open(fp,encoding='utf-8-sig')))
print('列',list(rows[0].keys()),'行',len(rows))
# 桶分布
c=collections.Counter(r.get('桶码') or r.get('桶') or '' for r in rows)
for k,n in sorted(c.items(),key=lambda kv:-kv[1]): print(' ',k,n)
# 年级 join 库
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
qidcol=[k for k in rows[0].keys() if 'id' in k.lower()][0]
by=collections.Counter()
for r in rows:
    q=con.execute("SELECT r.grade,r.subject FROM questions q JOIN resources r ON q.resource_id=r.id WHERE q.id=?",(r[qidcol],)).fetchone()
    if q: by[(q['grade'],q['subject'])]+=1
con.close()
print('\n年级×学科 在池病害:')
for k,n in sorted(by.items(),key=lambda kv:-kv[1]): print(' ',k,n)
