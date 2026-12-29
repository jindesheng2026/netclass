# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections, time
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap=qa._subject_map(con)
active={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
rows=con.execute("SELECT id,resource_id,stem,qtype,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
print("在池",len(rows),"复扫中…")
t0=time.time()
hit=collections.Counter(); hit_sev=collections.Counter(); unflag=collections.Counter(); sev1_unflag=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(d["resource_id"],"")
    try: res=qa.check_q(d)
    except Exception as e: continue
    for flag,sev,detail in res:
        hit[flag]+=1; hit_sev[(flag,sev)]+=1
        if r["id"] not in active:
            unflag[flag]+=1
            if sev==1: sev1_unflag.append((r["id"],r["resource_id"],flag,detail or "",(r["stem"] or "")[:30]))
print("耗时 %.1fs"%(time.time()-t0))
print("--- 命中 flag/sev ---")
for (f,s),n in hit_sev.most_common():
    print("  sev%s %-24s %d"%(s,f,n))
print("--- 未挂 active 标命中 ---")
for f,n in unflag.most_common():
    print("  %-24s %d"%(f,n))
print("--- 未挂标 sev1 漏网",len(sev1_unflag))
for x in sev1_unflag[:20]: print("  #%d rid=%s %s | %s"%(x[0],x[1],x[2],x[4]))
con.close()
