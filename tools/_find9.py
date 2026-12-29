import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
n=0
for r in c.execute("select id,resource_id,seq,qtype,stem,answer,analysis,has_answer,pickable from questions where analysis like '%共9小题%' or analysis like '%共 9 小题%' or stem like '%共9小题%'"):
    n+=1
    print("#%d 卷%d seq=%s %s pick=%s has=%s" % (r['id'],r['resource_id'],r['seq'],r['qtype'],r['pickable'],r['has_answer']))
    print("  stem:",repr((r['stem'] or '')[:150]))
    print("  ans :",repr((r['answer'] or '')[:60]))
    print("  ana :",repr((r['analysis'] or '')[:200]))
    print()
    if n>=5: break
print("命中",n)
