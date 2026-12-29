# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, datetime, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
IDS=(334289,627006,334097,607840,337174)
QNUM=re.compile(r"(?:^|\s)([0-9]{1,2})[．.、]")
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
bak=[]; fixed=[]
for qid in IDS:
    r=con.execute("SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE id=? AND pickable=1",(qid,)).fetchone()
    if not r: continue
    st=r["stem"] or ""; ms=list(QNUM.finditer(st))
    body=st[ms[0].start():].strip() if ms else st
    opts=json.loads(r["options"] or "[]")
    if len(body)<8 or not (isinstance(opts,list) and len(opts)>=2): continue
    bak.append((r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520m_strip",ts))
    con.execute("UPDATE questions SET stem=? WHERE id=?",(body,r["id"]))
    fixed.append(r["id"])
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
# 挂修复标 sev0
findings=[{"qid":q,"rid":next(x[1] for x in bak if x[0]==q),"flag":"stem_head_trim","sev":0,"detail":"剥除开头知识点引导语/大题头，保留题号题面"} for q in fixed]
qa.save(con,findings,source="d520m_strip")
con.commit()
for q in fixed:
    r=con.execute("SELECT stem FROM questions WHERE id=?",(q,)).fetchone()
    print("#%d 新干:[%s]"%(q,r["stem"][:40]))
with open(os.path.join(ROOT,"data","export","d520m_strip.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid"])
    for x in bak: w.writerow([x[0],x[1]])
print("修复",len(fixed))
con.close()
