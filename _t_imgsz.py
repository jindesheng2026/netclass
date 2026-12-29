import sqlite3, collections, os
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=180)
print("== images 数量分布（在池题）==")
for row in c.execute("""select case when n=0 then '0' when n<=2 then '1-2' when n<=5 then '3-5' when n<=9 then '6-9' when n<=19 then '10-19' when n<=49 then '20-49' else '50+' end b,
 count(*) from (select json_array_length(images) n from questions where pickable=1 and images is not null) group by b order by b"""):
    print(" ",row)
print()
print("== 单题 >=10 张图的题 / 卷 / 格式 ==")
rows=c.execute("""select q.id,q.resource_id,json_array_length(q.images) n,r.name
 from questions q join resources r on r.id=q.resource_id
 where q.pickable=1 and q.images is not null and json_array_length(q.images)>=10""").fetchall()
print("题数:",len(rows),"卷数:",len({r[1] for r in rows}))
ext=collections.Counter(os.path.splitext(r[3])[1].lower() for r in rows)
print("卷格式:",dict(ext))
big=sorted(rows,key=lambda x:-x[2])[:12]
for r in big: print(" ",r[0],r[1],r[2],"张",r[3][:55])
print()
print("== 卷 26811 全部题 images 数 ==")
for row in c.execute("select id,seq,json_array_length(images) n,qtype from questions where resource_id=26811 order by seq"): print(" ",row)
