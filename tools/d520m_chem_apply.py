# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
IDS=(1543481,1578713,1602305,1603680)
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
findings=[]; bak=[]
for qid in IDS:
    r=con.execute("SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE id=? AND pickable=1",(qid,)).fetchone()
    if not r: continue
    findings.append({"qid":r["id"],"rid":r["resource_id"],"flag":"bare_section_head","sev":1,
                     "detail":"题干为相对原子质量/g取值/卷型说明残片，无题面，答案解析均空"})
    bak.append((r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520m_chem",ts))
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
qa.save(con,findings,source="d520m_chem")
con.commit()
for qid in IDS:
    r=con.execute("SELECT pickable FROM questions WHERE id=?",(qid,)).fetchone()
    print("#%d pick=%d"%(qid,r["pickable"]))
with open(os.path.join(ROOT,"data","export","d520m_chem.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid"])
    for x in bak: w.writerow([x[0],x[1]])
print("出池",len(findings))
con.close()
