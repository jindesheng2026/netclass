# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
sys.path.insert(0,os.path.join(ROOT,"tools"))
import issue_scan as IS
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
# registry code -> fn 名
fmap={"R01":"py_frag_111","R02":"py_r02_hold","R04":"py_ana_dup",
      "R05":"py_notice_line","R07":"py_r07_tail","R09":"py_r09_stem_onlyopt"}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
hit=collections.defaultdict(list)
for r in rows:
    opts=(r["options"] or "").strip()
    for code,fn in fmap.items():
        # R07 真命中须选项为空（audit _to_finding 1190 行口径）
        if code=="R07" and opts not in ("","[]"): continue
        try:
            ok=IS.FILTERS[fn](r["stem"],r["answer"],r["analysis"])
        except Exception:
            ok=False
        if ok:
            hit[code].append((r["id"],r["resource_id"],r["qtype"],opts,(r["stem"] or ""),(r["answer"] or "")))
for code,L in hit.items():
    print("\n==== %s n=%d ===="%(code,len(L)))
    random.seed(41)
    for x in random.sample(L,min(6,len(L))):
        print("  #%d rid%s [%s] opts=%s 答:%s | 干:%s"%(x[0],x[1],x[2],x[3][:8],x[5][:12],x[4].replace("\n"," ")[:40]))
con.close()
