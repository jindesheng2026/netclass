import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
n=0
for r in c.execute("select id,resource_id,seq,qtype,stem,answer,analysis,has_answer,pickable,score from questions where (stem like '%18n%' and (stem like '%2n%' or stem like '%2 n%'))"):
    n+=1
    print("#%d 卷%d seq=%s %s %s分 pick=%s has=%s" % (r['id'],r['resource_id'],r['seq'],r['qtype'],r['score'],r['pickable'],r['has_answer']))
    print("  stem:",repr((r['stem'] or '')[:300]))
    print("  ans :",repr((r['answer'] or '')[:60]))
    if n>=6: break
print("命中",n)
print()
print("--- 全库含【详解】的题干数 ---")
for q in ("select count(*) from questions where stem like '%【详解】%'",
          "select count(*) from questions where stem like '%【答案】%'",
          "select count(*) from questions where stem like '%【分析】%'"):
    print(q.split("like")[1].strip(), c.execute(q).fetchone()[0])
