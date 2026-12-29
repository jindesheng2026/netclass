# -*- coding: utf-8 -*-
import os, sys, sqlite3, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True)
rows=con.execute("""SELECT q.resource_id, res.path, COUNT(*) c,
  SUM(CASE WHEN q.has_answer=1 THEN 1 ELSE 0 END) ans
  FROM questions q JOIN resources res ON res.id=q.resource_id
  WHERE res.path LIKE 'D:%' GROUP BY q.resource_id""").fetchall()
miss=[]; ok=0; okc=0
for rid,path,c,ans in rows:
    if not os.path.exists(path): miss.append((rid,path,c,ans))
    else: ok+=1; okc+=c
miss.sort(key=lambda x:-x[2])
os.makedirs(os.path.join(ROOT,'scratch','D39'),exist_ok=True)
with open(os.path.join(ROOT,'scratch','D39','D_dlock_missing.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['rid','path','qcount','with_answer'])
    for r in miss: w.writerow(r)
print('可读卷',ok,'可读题',okc,'缺失卷',len(miss),'缺失题',sum(r[2] for r in miss))
print('缺失答案题',sum(r[3] for r in miss))
for r in miss[:15]: print('  rid%s %s题 | %s'%(r[0],r[2],r[1]))
con.close()
