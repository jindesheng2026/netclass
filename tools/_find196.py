import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
for rid in (1949910,1965996):
    r=c.execute("select * from questions where id=?",(rid,)).fetchone()
    print("="*60)
    print("#%d 卷%d seq=%s %s pick=%s has=%s" % (r['id'],r['resource_id'],r['seq'],r['qtype'],r['pickable'],r['has_answer']))
    print("stem:",repr(r['stem']))
    print("options:",repr((r['options'] or '')[:120]))
    print("answer:",repr(r['answer']))
    print("analysis:",repr((r['analysis'] or '')[:400]))
print("="*60)
print("卷737843 seq 11-15：")
for r in c.execute("select id,seq,qtype,substr(stem,1,60) s,substr(analysis,1,60) a from questions where resource_id=737843 and seq between 11 and 15 order by seq"):
    print(" #%d seq=%s %s stem=%r ana=%r" % (r['id'],r['seq'],r['qtype'],r['s'],r['a']))
