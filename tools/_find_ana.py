import sqlite3
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory=sqlite3.Row
print("--- analysis 含 2n(n-3)(n+3) 类 ---")
n=0
for r in c.execute("select id,resource_id,seq,qtype,stem,answer,analysis,has_answer,pickable from questions where analysis like '%18n%' and (analysis like '%n-3%' or analysis like '%n－3%' or analysis like '%因式分解%')"):
    n+=1
    print("#%d 卷%d seq=%s %s pick=%s has=%s" % (r['id'],r['resource_id'],r['seq'],r['qtype'],r['pickable'],r['has_answer']))
    print("  stem:",repr((r['stem'] or '')[:120]))
    print("  ans :",repr((r['answer'] or '')[:60]))
    print("  ana :",repr((r['analysis'] or '')[:220]))
    print()
    if n>=6: break
print("命中",n)
print()
print("--- 题干为空但解析很长的题（全库） ---")
print(c.execute("select count(*) from questions where length(trim(coalesce(stem,'')))<6 and length(coalesce(analysis,''))>60").fetchone()[0])
print("--- 题干含『故答案为』 ---")
print(c.execute("select count(*) from questions where stem like '%故答案为%'").fetchone()[0])
