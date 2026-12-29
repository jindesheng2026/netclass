import sqlite3
c=sqlite3.connect(r'E:\jin\netclass\data\app.db',timeout=60); c.text_factory=str
print('带"如图/图"但无图：')
for x in c.execute("""select id,seq,substr(stem,1,40),coalesce(images,'') from questions where resource_id=738486 and (stem like '%如图%' or stem like '%下图%' or stem like '%观察下列%') order by seq"""):
    print(x[0],x[1],'|',x[2],'| images=',repr(x[3])[:60])
print('全卷 images 非空:',c.execute("select count(*) from questions where resource_id=738486 and coalesce(images,'') not in ('','[]')").fetchone()[0])
print('全卷题数:',c.execute("select count(*) from questions where resource_id=738486").fetchone()[0])
