# -*- coding: utf-8 -*-
"""D522 KEEP9 复核：1578662 整页大图二次残片错挂冗余删除。备份->清九表->OUTDEL->物理删->回归。--dry|--apply"""
import sqlite3, csv, os, sys, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
APPLY="--apply" in sys.argv
IDS=[1578662]
REASON={1578662:"FRAG_DUP"}
EXEMPT={1203066,1202862,1048129,143400,807060}
REL={"quality_flags":"qid","qc_baseline":"qid","question_fp":"qid","manual_block":"qid",
 "q_issue_tags":"qid","q_report":"qid","question_clean_archive":"question_id",
 "golden_truth":"qid","answers":"question_id"}
con=sqlite3.connect(DB if APPLY else r"file:%s?mode=ro"%DB,uri=not APPLY,timeout=180000)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
def q1(s): return con.execute(s).fetchone()[0]
print("删除前：总",q1("SELECT count(*) FROM questions"),"在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "golden",q1("SELECT count(*) FROM golden_truth"),"answers",q1("SELECT count(*) FROM answers"))

live={}
for r in con.execute("SELECT id,pickable,answer,analysis,has_answer FROM questions WHERE id=?",IDS):
    live[r["id"]]=dict(r)
for i in IDS:
    if i not in live: print("  不在池",i)
pool=[i for i in IDS if live.get(i) and live[i]["pickable"]==1]
gold=con.execute("SELECT count(*) FROM golden_truth WHERE qid=?",IDS).fetchone()[0]
ans=con.execute("SELECT count(*) FROM answers WHERE question_id=?",IDS).fetchone()[0]
ex=[i for i in IDS if i in EXEMPT]
ne=[i for i in IDS if live.get(i) and (live[i]["answer"]!="" or live[i]["analysis"]!="")]
# 九表绑定
bind={}
for t,col in REL.items():
    n=con.execute(f"SELECT count(*) FROM {t} WHERE {col}=?",IDS).fetchone()[0]
    if n: bind[t]=n
print("现存",len(live),"在池",len(pool),"golden",gold,"answers",ans,"豁免",ex,"ans/ana非空",ne,"九表绑定",bind)
if len(IDS)!=1 or len(pool)!=1 or gold or ans or ex or ne or bind:
    print("中止：护栏不符"); con.close(); sys.exit(1)

stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak=os.path.join(EXP,f"d522_frag_dup_del_bak_{stamp}.csv")
with open(bak,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp); w.writerow(["qid","rid","reason","qtype","has_answer","stem","options","answer","analysis","images"])
    for q in IDS:
        d=con.execute("SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
        if d:
            w.writerow([d[0],d[1],REASON[q],d[2],d[3],(d[4] or "").replace("\n"," "),
                (d[5] or "").replace("\n"," "),(d[6] or "").replace("\n"," "),(d[7] or "").replace("\n"," "),d[8] or ""])
print("备份",bak)
if not APPLY:
    print("DRY"); con.close(); sys.exit(0)

now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")
for q in IDS:
    d=con.execute("SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
    if d:
        con.execute("INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (d[0],d[1],REASON[q],d[2],d[3],d[4] or "",d[5] or "",d[6] or "",d[7] or "",d[8] or "",now))
con.commit()
for t,col in REL.items():
    con.execute(f"DELETE FROM {t} WHERE {col}=?",IDS)
con.commit()
for q in IDS:
    rid=con.execute("SELECT resource_id FROM questions WHERE id=?",(q,)).fetchone()
    rid=rid[0] if rid else None
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (q,rid,"OUTDEL","d522_FRAG","整页大图二次选项残片错挂冗余，第19题已有独立记录",2,now))
con.commit()
con.execute("DELETE FROM questions WHERE id=?",IDS); con.commit()
left=con.execute("SELECT count(*) FROM questions WHERE id=?",IDS).fetchone()[0]
print("DEL 残留",left)
for t,col in REL.items():
    dang=con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS (SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    if dang: print("  孤儿",t,dang)
print("删除后：总",q1("SELECT count(*) FROM questions"),"在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "golden",q1("SELECT count(*) FROM golden_truth"),"answers",q1("SELECT count(*) FROM answers"))
con.close()
