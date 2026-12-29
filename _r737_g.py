import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
print("A. 同卷 answer 长文本重复>=3 的卷：")
rows=db.qall("""select resource_id rid, count(*) n from (
  select resource_id, answer, count(*) c from questions
  where pickable=1 and answer is not null and length(answer)>3
  group by resource_id, answer having c>=3) t
 group by resource_id order by n desc limit 15""")
print("  卷数", db.q1("""select count(*) c from (select resource_id from (
  select resource_id, answer, count(*) c from questions
  where pickable=1 and answer is not null and length(answer)>3
  group by resource_id, answer having c>=3) t group by resource_id)""")["c"])
for r in rows: print("   rid", r["rid"], "同答重复组", r["n"])
print()
print("B. 同卷 stem 完全重复>=2 的卷：")
c2=db.q1("""select count(*) c from (select resource_id from (
  select resource_id, stem, count(*) c from questions
  where pickable=1 group by resource_id, stem having c>=2) t group by resource_id)""")["c"]
print("  卷数", c2)
rows=db.qall("""select resource_id rid, max(c) mx, sum(c) sm from (
  select resource_id, stem, count(*) c from questions where pickable=1
  group by resource_id, stem having c>=2) t group by resource_id order by sm desc limit 10""")
for r in rows: print("   rid", r["rid"], "最大重复", r["mx"], "重复行合计", r["sm"])
