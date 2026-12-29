import sys, os; sys.path.insert(0,r"E:\jin\netclass")
import db
print("answer含IMG:",db.q1("select count(*) c from questions where pickable=1 and answer like ?",("%【IMG:%",))["c"])
print("answer含IMG且stem不含:",db.q1("select count(*) c from questions where pickable=1 and answer like ? and stem not like ?",("%【IMG:%","%【IMG:%"))["c"])
print("answer含IMG且stem图数=1:",db.q1("select count(*) c from questions where pickable=1 and answer like ? and stem like ?",("%【IMG:%","%【IMG:%"))["c"])
rid=739843
rows=db.qall("select id,seq,stem,answer from questions where resource_id=? and pickable=1",(rid,))
print("该卷题数",len(rows))
hit=0
for r in rows:
    if "p739843_p5_5" in (r["stem"] or "") or "p739843_p5_4" in (r["stem"] or ""): hit+=1
print("该卷 stem 带二维码/logo 的题:",hit)
print("该卷题量/答案含图:",sum(1 for r in rows if "【IMG:" in (r["answer"] or "")))
