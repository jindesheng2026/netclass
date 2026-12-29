import sys, collections; sys.path.insert(0,r"E:\jin\netclass")
import db, qc_rules as q
st=collections.Counter(); ids=[]
COND="stem like '%【IMG:%' or options like '%【IMG:%' or answer like '%【IMG:%' or analysis like '%【IMG:%'"
with db.db() as conn:
    conn.execute("PRAGMA busy_timeout=900000"); cur=0
    while True:
        rows=conn.execute("select id,stem,options,answer,analysis,qtype from questions where id>? and (%s) order by id limit 5000"%COND,(cur,)).fetchall()
        if not rows: break
        for r in rows:
            cur=r[0]
            ok,det=q.t11_img_head({"stem":r[1],"options":r[2],"answer":r[3],"analysis":r[4]}, {})
            if ok:
                st[det["field"]]+=1
                if len(ids)<3000: ids.append(r[0])
print("T11 断头命中", sum(st.values()), dict(st))
print("样例id", ids[:5])
