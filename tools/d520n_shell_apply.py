# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
rows=list(csv.DictReader(open(os.path.join(ROOT,"data","export","d520n_shell.csv"),encoding="utf-8-sig")))
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
findings=[]; bak=[]
for r in rows:
    qid=int(r["qid"]); rid=int(r["rid"])
    q=con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=? AND pickable=1",(qid,)).fetchone()
    if not q: continue
    findings.append({"qid":qid,"rid":rid,"flag":"stem_answer_shell","sev":2,
        "detail":"题干疑似阅读/文言/英语答案叙述段，无提问结构、选项答案解析均空；判据未达闸，留档待回源核对"})
    bak.append((qid,rid,q["stem"],q["answer"],q["analysis"],"d520n_shell",ts))
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
qa.save(con,findings,source="d520n_shell")
con.commit()
print("挂sev2留档",len(findings))
for qid in [int(r["qid"]) for r in rows][:5]:
    x=con.execute("SELECT pickable FROM questions WHERE id=?",(qid,)).fetchone()
    print("  #%d pick=%d"%(qid,x["pickable"]))
con.close()
