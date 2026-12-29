# -*- coding: utf-8 -*-
"""D537 残留桶不可回补删除 1,425。
删除档：r16_img 答案图不可回补 / r16_long 多问长解析回补不安全 / r02_shell_both 答案壳双缺 / r02_shell_an_on 答案壳解析在。
留档 529（frag 文本数字混有效答案）。护栏 golden/answers/manual_block=0。--dry/--apply"""
import sqlite3, csv, os, sys, datetime, collections
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
APPLY="--apply" in sys.argv
REL={"quality_flags":"qid","qc_baseline":"qid","question_fp":"qid","manual_block":"qid",
     "q_issue_tags":"qid","q_report":"qid","question_clean_archive":"question_id",
     "golden_truth":"qid","answers":"question_id"}
plan=[r for r in csv.DictReader(open(os.path.join(EXP,"d537_del_plan.csv"),encoding="utf-8-sig")) if r["bucket"]=="del"]
delq=sorted(int(r["qid"]) for r in plan); tier={int(r["qid"]):r["tier"] for r in plan}
print("计划删除",len(delq),"| 分层",dict(collections.Counter(tier.values())))
con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB, uri=not APPLY, timeout=120)
con.execute("PRAGMA busy_timeout=300000")
alive=pool=g=an=mb=0
for i in range(0,len(delq),900):
    b=delq[i:i+900]; h=",".join("?" for _ in b)
    alive+=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})",b).fetchone()[0]
    pool+=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h}) AND pickable=1",b).fetchone()[0]
    g+=con.execute(f"SELECT count(*) FROM golden_truth WHERE qid IN ({h})",b).fetchone()[0]
    an+=con.execute(f"SELECT count(*) FROM answers WHERE question_id IN ({h})",b).fetchone()[0]
    mb+=con.execute(f"SELECT count(*) FROM manual_block WHERE qid IN ({h})",b).fetchone()[0]
print("现存",alive,"在池",pool,"golden",g,"answers",an,"manual_block",mb)
if alive!=len(delq) or pool!=len(delq) or g or an or mb:
    print("中止：护栏不符"); con.close(); sys.exit(1)
stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak=os.path.join(EXP,f"d537_del_bak_{stamp}.csv")
with open(bak,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp); w.writerow(["qid","rid","tier","qtype","has_answer","stem","options","answer","analysis","images"])
    for q in delq:
        d=con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images FROM questions WHERE id=?""",(q,)).fetchone()
        if d: w.writerow([d[0],d[1],tier[q],d[2],d[3],(d[4] or "").replace("\n"," "),(d[5] or "").replace("\n"," "),
            (d[6] or "").replace("\n"," "),(d[7] or "").replace("\n"," "),d[8] or ""])
print("备份CSV",bak)
if not APPLY: print("DRY（未写库）"); con.close(); sys.exit(0)
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
  qid INTEGER,rid INTEGER,src TEXT,qtype TEXT,has_answer INTEGER,stem TEXT,options TEXT,answer TEXT,analysis TEXT,images TEXT,at TEXT)""")
for q in delq:
    d=con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images FROM questions WHERE id=?""",(q,)).fetchone()
    if d: con.execute("INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)",
        (d[0],d[1],"D537",d[2],d[3],d[4] or "",d[5] or "",d[6] or "",d[7] or "",d[8] or "",now))
con.commit()
for i in range(0,len(delq),1000):
    b=delq[i:i+1000]; h=",".join("?" for _ in b)
    for t,col in REL.items(): con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})",b)
con.commit()
for q in delq:
    rid=con.execute("SELECT resource_id FROM questions WHERE id=?",(q,)).fetchone()
    con.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
        (q,rid[0] if rid else None,"OUTDEL","d537_del",f"残留桶不可回补/{tier[q]}","qa",now))
con.commit()
for i in range(0,len(delq),1000):
    b=delq[i:i+1000]; h=",".join("?" for _ in b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})",b)
con.commit()
left=0
for i in range(0,len(delq),1000):
    b=delq[i:i+1000]; h=",".join("?" for _ in b)
    left+=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})",b).fetchone()[0]
print("DEL残留",left)
for t,col in REL.items():
    dang=con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS (SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    if dang: print("  孤儿",t,dang)
q1=lambda s:con.execute(s).fetchone()[0]
print("剩余总题",q1("SELECT count(*) FROM questions"),"| 在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外",q1("SELECT count(*) FROM questions WHERE pickable=0"),"| golden",q1("SELECT count(*) FROM golden_truth"),
      "| answers",q1("SELECT count(*) FROM answers"))
con.close()
