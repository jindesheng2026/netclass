import sys; sys.path.insert(0,r"E:\jin\netclass")
import db
with db.db() as conn:
    c=conn.cursor(); c.execute("PRAGMA busy_timeout=900000")
    c.execute("delete from questions where resource_id=737469 and id between 2259642 and 2259677")
    print("删除", c.rowcount)
    c.execute("create table if not exists _r737_drydup_bak as select * from questions where 0")
    n=c.execute("select count(*), sum(pickable) from questions where resource_id=737469").fetchone()
    c.execute("select count(*) from questions where resource_id=737469 and pickable=1 and length(answer)>0")
    print("剩余", tuple(n))
    for r in c.execute("select seq,answer,length(answer) la,length(analysis) ln,has_answer from questions where resource_id=737469 and pickable=1 order by seq").fetchall():
        print(tuple(r))
