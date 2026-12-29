# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections, random, time
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rids=[r[0] for r in con.execute("SELECT DISTINCT resource_id FROM questions WHERE pickable=1")]
inpool={r[0] for r in con.execute("SELECT id FROM questions WHERE pickable=1")}
stat=collections.Counter(); sample={}
t0=time.time()
for i,rid in enumerate(rids):
    try:
        fs=qa.audit(con,rid,gate=True,families=("R",))
    except Exception as e:
        continue
    for f in fs:
        if f["qid"] not in inpool: continue
        stat[(f["flag"],f["sev"])]+=1
        sample.setdefault(f["flag"],[]).append((f["qid"],rid,f.get("detail","")))
    if i%5000==0:
        print("progress",i,"/",len(rids),"%.0fs"%(time.time()-t0))
print("\n=== R 族在池命中 ===")
for (fl,sev),n in stat.most_common():
    print("%-22s sev%s %d"%(fl,sev,n))
for fl,L in sample.items():
    print("\n---",fl,"抽样 ---")
    random.seed(31)
    for x in random.sample(L,min(5,len(L))):
        print("  #%d rid%s %s"%(x[0],x[1],x[2][:50]))
con.close()
