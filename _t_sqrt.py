import sqlite3,re
db=r"E:\jin\netclass\data\app.db"
c=sqlite3.connect(db,timeout=120)
print("== 卷 737572 内部 √ 情况 ==")
rows=c.execute("select id,seq,qtype,stem,options,length(stem) L from questions where resource_id=737572 order by seq").fetchall()
tot=len(rows); has=0
for qid,seq,qt,stem,opt,L in rows:
    n=stem.count("√")
    if n: has+=1
    print(qid,seq,qt,"√x%d"%n,"len%d"%L, (stem or "")[:60].replace("\n","\\n"))
print(f"-- 该卷 {tot} 题，含 √ 的 {has} 题")
print()
print("== 全库 √ 覆盖率（按学科）==")
for subj,tot2,h2 in c.execute("""
select r.subject, count(*) n, sum(case when instr(q.stem,'√')>0 then 1 else 0 end) h
from questions q join resources r on r.id=q.resource_id
where q.pickable=1 group by r.subject order by n desc limit 8"""):
    print(subj,tot2,h2, "%.2f%%"%(100.0*h2/tot2))
