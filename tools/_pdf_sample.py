import sqlite3, re, sys, json, random
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
ids=[r[0] for r in con.execute("select distinct cast(substr(题干,1,0) as int) from (select 1 as 题干)")] if False else None
# 直接取 PDF 卷 choice 全部 + 随机 solve 12 条
q1=con.execute("""select q.id,q.qtype,q.stem,q.options,r.ext from questions q join resources r on q.resource_id=r.id
 where r.subject='数学' and q.pickable=1 and r.ext='.pdf' and q.qtype='choice'
 and (q.stem like '%+＝%' or q.stem like '%-＝%' or q.stem like '%×＝%' or q.stem like '%÷＝%'
      or q.stem like '%+=%' or q.stem like '%-=%' or q.stem like '%×=%' or q.stem like '%÷=%')
 limit 16""").fetchall()
print("=== PDF 选择题命中 ===")
for r in q1:
    print("#%s 题干:%s" % (r["id"], (r["stem"] or "")[:220].replace("\n"," / ")))
    print("   选项:", json.loads(r["options"] or "[]"))
# 随机 12 条 solve
q2=con.execute("""select q.id,q.stem from questions q join resources r on q.resource_id=r.id
 where r.subject='数学' and q.pickable=1 and r.ext='.pdf' and q.qtype='solve'
 and (q.stem like '%+＝%' or q.stem like '%-＝%' or q.stem like '%×＝%' or q.stem like '%÷＝%'
      or q.stem like '%+=%' or q.stem like '%-=%' or q.stem like '%×=%' or q.stem like '%÷=%')
 order by random() limit 12""").fetchall()
print("\n=== PDF 解答题随机 12 ===")
for r in q2:
    print("#%s %s" % (r["id"], (r["stem"] or "")[:260].replace("\n"," / ")))
