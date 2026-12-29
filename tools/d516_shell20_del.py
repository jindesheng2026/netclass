# -*- coding: utf-8 -*-
"""D516 纯图留档复核 DEL 10 道（题面/答案塌陷、回源不可修）物理删除。
护栏：现存==在池、golden=0、answers=0、豁免=0；备份 CSV+宽表→清九表→OUTDEL→物理删→回归。
判定台账 _d516_shell20_判定_20261218.csv，verdict=DEL。
用法: python tools/d516_shell20_del.py [--dry]
"""
import sqlite3, csv, os, sys, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
APPLY="--dry" not in sys.argv
EXEMPT={1203066,1202862,1048129,143400,807060}
REL={"quality_flags":"qid","qc_baseline":"qid","question_fp":"qid","manual_block":"qid",
     "q_issue_tags":"qid","q_report":"qid","question_clean_archive":"question_id",
     "golden_truth":"qid","answers":"question_id"}
with open(os.path.join(EXP,"_d516_shell20_判定_20261218.csv"),encoding="utf-8-sig") as f:
    rows=list(csv.DictReader(f))
TARGET=[int(r["qid"]) for r in rows if r["verdict"]=="DEL"]
REASON={int(r["qid"]):r["判定依据"] for r in rows if r["verdict"]=="DEL"}
con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB,uri=not APPLY,timeout=180)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
live={}
for q in TARGET:
    r=con.execute("SELECT id,pickable FROM questions WHERE id=?",(q,)).fetchone()
    live[q]=r["pickable"] if r else None
IDS=[q for q in TARGET if live.get(q)==1]
miss=[q for q in TARGET if q not in live]
g=set(); ab=[]
for i in range(0,len(IDS),900):
    b=IDS[i:i+900]; h=",".join("?"*len(b))
    for r in con.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({h})",b): g.add(r["qid"])
    ab+=[r[0] for r in con.execute(f"SELECT question_id FROM answers WHERE question_id IN ({h})",b)]
exempt=[q for q in IDS if q in EXEMPT]
print("台账",len(TARGET),"| 在池",len(IDS),"| 缺失",len(miss),"| golden",len(g),"answers",len(ab),"豁免",exempt)
if len(IDS)!=len(TARGET) or g or ab or exempt:
    print("中止：护栏不符"); con.close(); sys.exit(1)
for t,col in REL.items():
    n=con.execute(f"SELECT COUNT(*) FROM {t} WHERE {col} IN ({','.join('?' for _ in IDS)})",IDS).fetchone()[0]
    if n: print("  绑定",t,n)
stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak=os.path.join(EXP,"d516_shell20_del_bak_%s.csv"%stamp)
with open(bak,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp)
    w.writerow(["qid","rid","reason","qtype","has_answer","stem","options","answer","analysis","images"])
    for q in IDS:
        d=con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images FROM questions WHERE id=?""",(q,)).fetchone()
        if d: w.writerow([d[0],d[1],REASON.get(q,"SHELL20_DEL"),d[2],d[3],
            (d[4] or "").replace("\n"," "),(d[5] or "").replace("\n"," "),(d[6] or "").replace("\n"," "),
            (d[7] or "").replace("\n"," "),d[8] or ""])
print("备份 CSV",bak)
if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")
for q in IDS:
    d=con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images FROM questions WHERE id=?""",(q,)).fetchone()
    if not d: continue
    con.execute("INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        (d[0],d[1],"SHELL20_DEL",d[2],d[3],d[4] or "",d[5] or "",d[6] or "",d[7] or "",d[8] or "",now))
con.commit()
for i in range(0,len(IDS),1000):
    b=IDS[i:i+1000]; h=",".join("?" for _ in b)
    for t,col in REL.items(): con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})",b)
con.commit()
for q in IDS:
    rid=con.execute("SELECT resource_id FROM questions WHERE id=?",(q,)).fetchone()
    rid=rid[0] if rid else None
    con.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
        (q,rid,"OUTDEL","d516_shell20",REASON.get(q,"纯图题答案塌陷不可修"),2,now))
con.commit()
for i in range(0,len(IDS),1000):
    b=IDS[i:i+1000]; h=",".join("?" for _ in b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})",b)
con.commit()
left=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({','.join('?' for _ in IDS)})",IDS).fetchone()[0]
print("DEL 残留",left)
for t,col in REL.items():
    dang=con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS (SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    if dang: print("  孤儿",t,dang)
q1=lambda s: con.execute(s).fetchone()[0]
print("剩余总题",q1("SELECT count(*) FROM questions"),"| 在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外",q1("SELECT count(*) FROM questions WHERE pickable=0"),
      "| golden",q1("SELECT count(*) FROM golden_truth"),"| answers",q1("SELECT count(*) FROM answers"))
con.close()
