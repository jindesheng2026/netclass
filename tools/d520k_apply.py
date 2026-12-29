# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
IDS=(1062232,1064975,2096694)
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory=sqlite3.Row
findings=[]
for qid in IDS:
    r=con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    con.execute("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",
                (r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520k_anl_swallow",ts))
    findings.append({"qid":r["id"],"rid":r["resource_id"],"flag":"anl_swallow","sev":1,
                     "detail":"解析尾部吞进下一题（第二题源标记），半截解析"})
qa.save(con,findings,source="d520k_anl_swallow")
con.commit()
# 终核
for qid in IDS:
    r=con.execute("SELECT pickable FROM questions WHERE id=?",(qid,)).fetchone()
    print("#%d pickable=%d"%(qid,r["pickable"]))
os.makedirs(os.path.join(ROOT,"data","export"),exist_ok=True)
with open(os.path.join(ROOT,"data","export","d520k_swallow.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid"])
    for q in findings: w.writerow([q["qid"],q["rid"]])
con.close()
