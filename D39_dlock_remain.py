# -*- coding: utf-8 -*-
import os, sys, sqlite3, csv
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.resource_id rid,res.path,COUNT(*) c,
 SUM(CASE WHEN q.has_answer=1 THEN 1 ELSE 0 END) ans
 FROM questions q JOIN resources res ON res.id=q.resource_id
 WHERE res.path LIKE 'D:%' GROUP BY q.resource_id""").fetchall()
bad=[]
for r in rows:
    if not os.path.exists(r['path']): bad.append((r['rid'],r['path'],r['c'],r['ans']))
bad.sort(key=lambda x:-x[2])
with open(os.path.join(ROOT,'scratch','D39','D_dlock_remain.csv'),'w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f); w.writerow(['rid','path','qcount','with_ans'])
    for b in bad: w.writerow(b)
print('剩余缺失卷',len(bad),'题',sum(b[2] for b in bad),'有答案',sum(b[3] for b in bad))
for b in bad[:15]: print('  rid%s 题%s | %s'%(b[0],b[2],b[1][-55:]))
con.close()
