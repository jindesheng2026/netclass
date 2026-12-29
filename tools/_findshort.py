import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
print("=== 题干极短但解析含【详解】 ===")
n=0
for r in c.execute("select id,resource_id,seq,qtype,length(stem) L,stem,analysis,has_answer,pickable from questions where length(coalesce(stem,''))<25 and analysis like '%【详解】%'"):
    n+=1
    print("#%d 卷%d seq=%s %s L=%s pick=%s has=%s" % (r['id'],r['resource_id'],r['seq'],r['qtype'],r['L'],r['pickable'],r['has_answer']))
    print("  stem:",repr((r['stem'] or '')[:90]))
    print("  ana :",repr((r['analysis'] or '')[:200]))
    print()
    if n>=5: break
print("命中",n)
