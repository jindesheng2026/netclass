import sys; sys.path.insert(0,r"E:\jin\netclass")
import db, qc_rules as q
rows=db.qall("select id,stem,options,answer,analysis from questions where pickable=1 and (stem like '%\ufffd%' or options like '%\ufffd%' or answer like '%\ufffd%' or analysis like '%\ufffd%')")
print("剩", len(rows))
for r in rows[:6]:
    print(r["id"], "judge:", q.t10_fffd(r, {})[0],
          "| stem fffd:", (r["stem"] or "").count("\ufffd"),
          "| opt:", (r["options"] or "").count("\ufffd"),
          "| ans:", (r["answer"] or "").count("\ufffd"),
          "| anl:", (r["analysis"] or "").count("\ufffd"))
