# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
IDS=(1044286,1044287,1044289,1044290,1044294,1044296,1044297,1044298,1044299)
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
findings=[]; bak=[]
for qid in IDS:
    q=con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=? AND pickable=1",(qid,)).fetchone()
    if not q: continue
    findings.append({"qid":qid,"rid":q["resource_id"],"flag":"relic_stem","sev":1,
        "detail":"题干为‘考点：’解析提炼段，无题面，选项空，答案/解析为邻题残片"})
    bak.append((qid,q["resource_id"],q["stem"],q["answer"],q["analysis"],"d520n_kpoint",ts))
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
qa.save(con,findings,source="d520n_kpoint")
con.commit()
for qid in IDS:
    x=con.execute("SELECT pickable FROM questions WHERE id=?",(qid,)).fetchone()
    print("  #%d pick=%d"%(qid,x["pickable"]))
with open(os.path.join(ROOT,"data","export","d520n_kpoint.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid"])
    for b in bak: w.writerow([b[0],b[1]])
print("出池",len(findings))
con.close()
