# -*- coding: utf-8 -*-
import sqlite3, os, sys, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(os.path.join(ROOT,"data","app.db"),timeout=180000)
con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
todo=[]
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,s,detail in qa.check_q(d):
        if flag=="stem_has_ans" and s==0:
            # 复算 patch
            findings=qa.check_q(d)
            pass
# 直接调 audit 单题拿 finding 结构：复用 check_q 返回 detail，patch 在 c 函数内部；这里用 repair 链路需要 finding dict
# 重新取：构造与 save 一致的 finding
import re
tn=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
bak=con.execute("SELECT COUNT(*) FROM _d518_bak").fetchone()[0]
print("bak before",bak)
fixed=0
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    res=qa.check_q(d)
    for flag,s,detail in res:
        if flag!="stem_has_ans" or s!=0: continue
        # 重跑判据取 patch：c_stem_has_ans 返回 dict 含 patch
        out=qa.c_stem_has_ans(d,{"subject":d["_subject"]})
        if not out or not out.get("patch"): continue
        p=out["patch"]
        con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                    (r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"stem_has_ans_sev0",tn))
        for k in ("stem","answer","analysis"):
            if k in p: con.execute("UPDATE questions SET %s=? WHERE id=?"%(k),(p[k],r["id"]))
        if "has_answer" in p:
            con.execute("UPDATE questions SET has_answer=? WHERE id=?",(int(p["has_answer"]),r["id"]))
        fixed+=1
        print("patched #%d -> stem=%r"%(r["id"],p.get("stem","")[:50]))
con.commit()
print("fixed",fixed)
con.close()
