import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
pats=["%化简： - =%","%x-1 x-1%","%化简： -%"]
for p in pats:
    rows=list(c.execute("select id,resource_id,seq,qtype,pickable,stem,answer,analysis from questions where stem like ? limit 4",(p,)))
    print("=== %s -> %d ==="%(p,len(rows)))
    for r in rows:
        print("#%d 卷%d seq=%s %s pick=%s"%(r['id'],r['resource_id'],r['seq'],r['qtype'],r['pickable']))
        print("  stem:",repr(r['stem']))
        print("  ans :",repr((r['answer'] or '')[:80]))
        print("  ana :",repr((r['analysis'] or '')[:100]))
