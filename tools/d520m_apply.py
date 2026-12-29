# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
IDS=(560169,1378894,1628638,1036286,1071252,1075261,1626754,1627628,1653633,1653883,1655033,1655379)
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
findings=[]; bak=[]
for qid in IDS:
    r=con.execute("SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE id=? AND pickable=1",(qid,)).fetchone()
    if not r: continue
    findings.append({"qid":r["id"],"rid":r["resource_id"],"flag":"bare_section_head","sev":1,
                     "detail":"题干为大题引导行/卷内常量或难度说明，题面丢失，选项/答案/解析为邻题错挂"})
    bak.append((r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520m_head",ts))
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
qa.save(con,findings,source="d520m_head")
con.commit()
for qid in IDS:
    r=con.execute("SELECT pickable FROM questions WHERE id=?",(qid,)).fetchone()
    print("#%d pick=%d"%(qid,r["pickable"]))
os.makedirs(os.path.join(ROOT,"data","export"),exist_ok=True)
with open(os.path.join(ROOT,"data","export","d520m_head.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid"])
    for x in bak: w.writerow([x[0],x[1]])
print("出池",len(findings))
con.close()
