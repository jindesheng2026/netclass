# -*- coding: utf-8 -*-
import sqlite3, os, sys
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
print("== 各科池渗透")
for s, n, p in c.execute("select r.subject,count(*),sum(q.pickable=1) from questions q join resources r on r.id=q.resource_id group by r.subject order by 2 desc"):
    print("  %-3s %7d  池 %7d  %.1f%%" % (s, n, p or 0, 100.0*(p or 0)/n))
print("== 池内带答案缺口")
for s, n, a in c.execute("select r.subject,count(*),sum(q.has_answer=1) from questions q join resources r on r.id=q.resource_id where q.pickable=1 group by r.subject order by 2 desc"):
    print("  %-3s 池 %7d  有答案 %7d  缺 %7d" % (s, n, a or 0, n-(a or 0)))
M = r"E:\jin\netclass\data\media"
d = [x for x in os.listdir(M) if x.isdigit()]
empty = sum(1 for x in d if not os.listdir(os.path.join(M, x)))
print("媒体目录 %d，空目录 %d" % (len(d), empty))
row = c.execute("""select count(distinct r.id), count(q.id) from resources r left join questions q on q.resource_id=r.id
 where r.name like '%知识点%' or r.name like '%公式%' or r.name like '%清单%' or r.name like '%提纲%'
    or r.name like '%汇编%' or r.name like '%口算%' or r.name like '%计算小超市%'""").fetchone()
print("名称像非试卷的卷:", row[0], "卷 /", row[1], "题")
