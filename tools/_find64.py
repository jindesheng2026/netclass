import sqlite3,re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
print("=== analysis 含「共9小题」+「64分」 ===")
n=0
for r in c.execute("select id,resource_id,seq,qtype,stem,analysis,has_answer,pickable from questions where (analysis like '%9小题%' and analysis like '%64分%') or (analysis like '%解答题%' and analysis like '%64分%')"):
    n+=1
    print("#%d 卷%d seq=%s %s pick=%s has=%s" % (r['id'],r['resource_id'],r['seq'],r['qtype'],r['pickable'],r['has_answer']))
    print("  stem:",repr((r['stem'] or '')[:110]))
    print("  ana :",repr((r['analysis'] or '')[:260]))
    print()
    if n>=5: break
print("命中",n)
print()
print("=== 题干含分节标题（本大题共/本题共N小题/选择题：本大题） ===")
for q in ("from questions where stem like '%本大题共%'",
          "from questions where stem like '%本题共%小题%'",
          "from questions where stem like '%选择题：%'",
          "from questions where stem like '%解答题：%'"):
    print(q[:60], "=", c.execute("select count(*) "+q).fetchone()[0])
