# -*- coding: utf-8 -*-
import csv, os, sqlite3
EXP=r'E:\jin\netclass\data\export'
con=sqlite3.connect(r'E:\jin\netclass\data\app.db'); con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,rid,grade,bucket,reason,stem,answer,ts FROM _r105_out_bak ORDER BY reason,id").fetchall()
fp=os.path.join(EXP,'_r105_首批出池台账_20261217.csv')
with open(fp,'w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f); w.writerow(['题目id','资源id','年级','桶','原因','题干摘要','答案摘要','ts'])
    for r in rows:
        w.writerow([r['id'],r['rid'],r['grade'],r['bucket'],r['reason'],(r['stem'] or '')[:60],(r['answer'] or '')[:30],r['ts']])
print('台账',len(rows),'->',fp)
# 按原因统计
import collections
c=collections.Counter(r['reason'] for r in rows)
print(dict(c))
con.close()
