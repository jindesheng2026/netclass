# -*- coding: utf-8 -*-
import os, sys, csv, sqlite3
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
conf=list(csv.reader(open(os.path.join(ROOT,'scratch','D39','D_drift_conflict.csv'),encoding='utf-8-sig')))[1:]
occ_ok=0; occ_bad=0
for rid,occ,old,new in conf:
    r=con.execute('SELECT path FROM resources WHERE id=?',(int(occ),)).fetchone()
    if r and os.path.exists(r['path']): occ_ok+=1
    else: occ_bad+=1
print('冲突77: 占用方可读',occ_ok,'占用方也坏',occ_bad)

# 全库 D盘可读率
rows=con.execute("""SELECT q.resource_id,res.path,COUNT(*) c FROM questions q
 JOIN resources res ON res.id=q.resource_id WHERE res.path LIKE 'D:%' GROUP BY q.resource_id""").fetchall()
ok=0; bad=0; badq=0; okq=0
for rid,path,c in rows:
    if os.path.exists(path): ok+=1; okq+=c
    else: bad+=1; badq+=c
print('D盘卷',len(rows),'可读卷',ok,'缺失卷',bad,'可读题',okq,'缺失题',badq)
con.close()
