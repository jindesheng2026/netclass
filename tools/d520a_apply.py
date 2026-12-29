# -*- coding: utf-8 -*-
# D520-A 落库：opt_resid sev2 挂复核标（不出池、不改题面）
import sqlite3, os, sys, csv, time
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB, timeout=180000)
con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
findings=[]; qids=[]
for r in rows:
    q=dict(r)
    for f,sev,det in qa.check_q(q):
        if f=="opt_resid":
            findings.append({"qid":r["id"],"rid":r["resource_id"],"flag":f,"sev":sev,"detail":det})
            qids.append((r["id"],r["resource_id"],r["qtype"],r["answer"],det))
            break
n=qa.save(con,findings,source="d520a_optresid")
con.commit()
print("挂标:",n)
out=os.path.join(ROOT,"data","export","d520a_opt_resid.csv")
with open(out,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp); w.writerow(["qid","rid","qtype","answer","detail"])
    w.writerows(qids)
# 复核
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
inb=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
fl=con.execute("SELECT COUNT(*) c FROM quality_flags WHERE flag='opt_resid' AND active=1").fetchone()["c"]
print("总:",tot," 在池:",inb," opt_resid active:",fl)
con.close()
