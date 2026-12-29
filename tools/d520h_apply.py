# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
IMG=qa.IMG_RE
LEAD=re.compile(r'^(解|答)$')
OP=re.compile(r'画|涂色|涂一涂|圈一圈|圈起来|连线|连一连|描|分割|折叠|位置|设计|补全|补画|摸一摸|标出|标一标')
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000")
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
findings=[]; bak=[]
for r in rows:
    a=r["answer"] or ""
    if IMG.search(a): continue
    na=qa._nz(IMG.sub("",a))
    if not na or not LEAD.match(na): continue
    if (r["analysis"] or "").strip(): continue
    if OP.search(r["stem"] or ""): continue
    findings.append({"qid":r["id"],"rid":r["resource_id"],"flag":"answer_lead_shell","sev":2,
                     "detail":"答案仅剩引导词「%s」，解析空，答案值丢失"%na})
    bak.append((r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520h_lead_shell",ts))
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
qa.save(con,findings,source="d520h_lead_shell")
con.commit()
os.makedirs(os.path.join(ROOT,"data","export"),exist_ok=True)
with open(os.path.join(ROOT,"data","export","d520h_lead_shell.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","answer"])
    for x in bak: w.writerow([x[0],x[1],x[3]])
print("挂 sev2 留档:",len(findings))
con.close()
