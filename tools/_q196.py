import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
r=c.execute("select id,resource_id,seq,pickable,stem,analysis from questions where id=1965996").fetchone()
print("stem:",repr(r[4]))
print("pickable:",r[3])
print("analysis 全文:",repr(r[5]))
print("="*40)
for x in c.execute("select id,seq,qtype,pickable,substr(stem,1,80),substr(analysis,1,60) from questions where resource_id=738497 and seq between 16 and 20 order by seq"):
    print("#%d seq=%s %s pick=%s\n  stem=%r\n  ana=%r"%(x[0],x[1],x[2],x[3],x[4],x[5]))
print("="*40)
print("卷 738497:",c.execute("select name,quality,pickable_count from (select name,quality,0 pickable_count from resources where id=738497)").fetchone() if 0 else c.execute("select name,quality from resources where id=738497").fetchone())
print("block:",c.execute("select * from pool_block where rid=738497").fetchone())
