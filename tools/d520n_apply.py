# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
IMG_RE=re.compile(r"【IMG:[^】]+】")
ANS_KEY=re.compile(r"^\s*[A-G]\s+\d+[．.、]\s*[A-G](?:\s+\d+[．.、]\s*[A-G])+")
KEY_LEAD=re.compile(r"^\s*[A-G]\s+\d+[．.、]")
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1 AND coalesce(trim(cond_reason),'')<>'' AND coalesce(cond_bad,0)=0").fetchall()
ids=[]
for r in rows:
    st=r["stem"] or ""
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    has_opt=isinstance(opts,list) and len(opts)>=2
    ae=not (r["answer"] or "").strip(); xae=not (r["analysis"] or "").strip()
    if not has_opt and ae and xae and (ANS_KEY.match(st) or KEY_LEAD.match(st)):
        ids.append(r)
print("命中答案串:",len(ids))
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
findings=[]; bak=[]
for r in ids:
    findings.append({"qid":r["id"],"rid":r["resource_id"],"flag":"answer_key_vol","sev":1,
        "detail":"题干为选择题答案字母列（答案串），无题面，选项/答案/解析均空"})
    bak.append((r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520n_answer_key",ts))
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
qa.save(con,findings,source="d520n_answer_key")
con.commit()
for r in ids:
    x=con.execute("SELECT pickable FROM questions WHERE id=?",(r["id"],)).fetchone()
    print("  #%d rid%d pick=%d"%(r["id"],r["resource_id"],x["pickable"]))
with open(os.path.join(ROOT,"data","export","d520n_answer_key.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid"]); 
    for b in bak: w.writerow([b[0],b[1]])
print("出池",len(findings))
con.close()
