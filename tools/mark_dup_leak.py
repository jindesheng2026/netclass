import csv, sqlite3, time
from collections import defaultdict
t0=time.time()
c=sqlite3.connect("data/app.db", timeout=90)
c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA synchronous=NORMAL")
rows=list(csv.DictReader(open('data/重复卷_A档_可直接标.csv',encoding='utf-8-sig')))
grp=defaultdict(list)
for r in rows: grp[r['组']].append(r)
marked=0; groups=0; skipped=0
log=open('data/_dup_mark.log','w',encoding='utf-8')
for k,g in grp.items():
    # 保留：答案多 > 体积大 > id 小
    g2=sorted(g, key=lambda r:(-int(r['答数']), -float(r['MB']), int(r['id'])))
    keep=int(g2[0]['id'])
    exists=c.execute("select count(*) from resources where id=?",(keep,)).fetchone()[0]
    if not exists: skipped+=len(g2)-1; continue
    groups+=1
    for r in g2[1:]:
        rid=int(r['id'])
        cur=c.execute("update resources set dup_of=? where id=? and (dup_of is null or dup_of<>?)",(keep,rid,keep))
        if cur.rowcount: marked+=1
        log.write('%d -> %d\n'%(rid,keep))
c.commit()
log.close()
print("标 dup：%d 组，%d 卷（跳过 %d），%.1f 秒" % (groups, marked, skipped, time.time()-t0))
print("全库 dup_of 非空:", c.execute("select count(*) from resources where dup_of is not null").fetchone()[0])
print("dup 指向失效:", c.execute("select count(*) from resources r where r.dup_of is not null and not exists(select 1 from resources x where x.id=r.dup_of)").fetchone()[0])
print("\n有效卷数（dup 为空）:", c.execute("select count(*) from resources where dup_of is null").fetchone()[0])
print("有题的有效卷:", c.execute("select count(distinct q.resource_id) from questions q join resources r on r.id=q.resource_id where r.dup_of is null").fetchone()[0])
c.close()
