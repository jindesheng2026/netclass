# -*- coding: utf-8 -*-
# D520-B 出池：选项抽空为标号 218 条（备份 _d518_bak → qa.save sev1）
import sqlite3, os, sys, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB, timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
con.execute("""CREATE TABLE IF NOT EXISTS _d518_bak(
  id INTEGER, rid INTEGER, stem TEXT, answer TEXT, analysis TEXT, flag TEXT, ts TEXT)""")
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1 AND qtype IN ('choice','multi')").fetchall()
findings=[]; bak=[]
for r in rows:
    for f,sev,det in qa.check_q(dict(r)):
        if f=="opt_bad" and "抽空" in det:
            findings.append({"qid":r["id"],"rid":r["resource_id"],"flag":f,"sev":sev,"detail":det})
            bak.append((r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],f,datetime.datetime.now().isoformat(timespec="seconds")))
            break
print("待出池:",len(findings))
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
n=qa.save(con,findings,source="d520b_optlabel")
con.commit()
# 复核
tot=con.execute("SELECT COUNT(*) c FROM questions").fetchone()["c"]
inb=con.execute("SELECT COUNT(*) c FROM questions WHERE pickable=1").fetchone()["c"]
fl=con.execute("SELECT COUNT(*) c FROM quality_flags WHERE flag='opt_bad' AND active=1").fetchone()["c"]
print("写入:",n," 总:",tot," 在池:",inb," opt_bad active:",fl)
out=os.path.join(ROOT,"data","export","d520b_opt_label.csv")
with open(out,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp); w.writerow(["qid","rid","detail"])
    w.writerows([(f["qid"],f["rid"],f["detail"]) for f in findings])
print("清单:",out)
con.close()
