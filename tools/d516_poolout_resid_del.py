# -*- coding: utf-8 -*-
"""D516 不可修族池外残留物理清理。
上一轮删除只清在池(pickable=1)题；本脚本清同属不可修五桶的池外(pickable=0)残留行。
护栏：现存且 pickable=0；golden=0、豁免=0；answers 绑定列出随题清理。不动在池题。
备份 CSV + 宽表 _pool_del_bak_full → 清九表 → q_review_log OUTPOOL_DEL → 物理删 → 回归。
用法: python tools/d516_poolout_resid_del.py --dry [--buckets=DOC_UNREAD,B_SRC_PARSE,...]
      python tools/d516_poolout_resid_del.py --apply --buckets=...
"""
import sqlite3, csv, os, sys, datetime, collections
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
TIER=os.path.join(EXP,"_d516_回源分层_20261218.csv")
APPLY="--apply" in sys.argv
EXEMPT={1203066,1202862,1048129,143400,807060}
REL={"quality_flags":"qid","qc_baseline":"qid","question_fp":"qid","manual_block":"qid",
     "q_issue_tags":"qid","q_report":"qid","question_clean_archive":"question_id",
     "golden_truth":"qid","answers":"question_id"}
bk_arg=[a.split("=",1)[1] for a in sys.argv if a.startswith("--buckets=")]
BUCKETS=set(bk_arg[0].split(",")) if bk_arg else {"DOC_UNREAD"}
rows=list(csv.DictReader(open(TIER,encoding="utf-8-sig")))
ids=[int(x["qid"]) for x in rows if x["bucket"] in BUCKETS]
reason={int(x["qid"]):x["bucket"] for x in rows if x["bucket"] in BUCKETS}
print("桶",sorted(BUCKETS),"台账",len(ids))

con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB,uri=not APPLY,timeout=180)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
live={}
for i in range(0,len(ids),900):
    b=ids[i:i+900]; h=",".join("?"*len(b))
    for r in con.execute(f"SELECT id,pickable FROM questions WHERE id IN ({h})",b): live[r["id"]]=r["pickable"]
POOL=[i for i in ids if live.get(i)==0]      # 仅池外（删除集）
INPOOL=[i for i in ids if live.get(i)==1]    # 在池题保留，跳过不删
miss=[i for i in ids if i not in live]
g=set(); ab=[]
for i in range(0,len(POOL),900):
    b=POOL[i:i+900]; h=",".join("?"*len(b))
    for r in con.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({h})",b): g.add(r["qid"])
    ab+=[r[0] for r in con.execute(f"SELECT question_id FROM answers WHERE question_id IN ({h})",b)]
exempt=[q for q in POOL if q in EXEMPT]
print("现存池外(删)",len(POOL),"| 在池(保留跳过)",len(INPOOL),"| 已删/缺失",len(miss))
print("golden",len(g),"answers",len(ab),"豁免",exempt)
if g or exempt:
    print("中止：护栏不符（golden/豁免），未写库"); con.close(); sys.exit(1)
for t,col in REL.items():
    n=con.execute(f"SELECT COUNT(*) FROM {t} WHERE {col} IN ({','.join('?' for _ in POOL)})",POOL).fetchone()[0]
    if n: print("  绑定",t,n)

stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
tag="_".join(sorted(BUCKETS))
bak=os.path.join(EXP,f"d516_poolout_resid_del_bak_{tag}.csv")
with open(bak,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp)
    w.writerow(["qid","rid","reason","bucket","qtype","has_answer","stem","options","answer","analysis","images"])
    for q in POOL:
        d=con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                         FROM questions WHERE id=?""",(q,)).fetchone()
        if d:
            w.writerow([d[0],d[1],reason[q],reason[q],d[2],d[3],(d[4] or "").replace("\n"," "),
                (d[5] or "").replace("\n"," "),(d[6] or "").replace("\n"," "),(d[7] or "").replace("\n"," "),d[8] or ""])
print("备份 CSV",bak)
if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")
for q in POOL:
    d=con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                     FROM questions WHERE id=?""",(q,)).fetchone()
    if not d: continue
    con.execute("""INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (d[0],d[1],reason[q],d[2],d[3],d[4] or "",d[5] or "",d[6] or "",d[7] or "",d[8] or "",now))
con.commit()
for i in range(0,len(POOL),1000):
    b=POOL[i:i+1000]; h=",".join("?" for _ in b)
    for t,col in REL.items(): con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})",b)
con.commit()
for q in POOL:
    rid=con.execute("SELECT resource_id FROM questions WHERE id=?",(q,)).fetchone()
    rid=rid[0] if rid else None
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
        (q,rid,"OUTPOOL_DEL","d516_poolout_resid",f"D516不可修池外残留删除/{reason[q]}",2,now))
con.commit()
for i in range(0,len(POOL),1000):
    b=POOL[i:i+1000]; h=",".join("?" for _ in b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})",b)
con.commit()
left=0
for i in range(0,len(POOL),1000):
    b=POOL[i:i+1000]; h=",".join("?" for _ in b)
    left+=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})",b).fetchone()[0]
print("DEL 残留",left)
for t,col in REL.items():
    dang=con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS "
        f"(SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    if dang: print("  孤儿",t,dang)
q1=lambda s: con.execute(s).fetchone()[0]
print("剩余总题",q1("SELECT count(*) FROM questions"),
      "| 在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "| 池外",q1("SELECT count(*) FROM questions WHERE pickable=0"),
      "| golden",q1("SELECT count(*) FROM golden_truth"),
      "| answers",q1("SELECT count(*) FROM answers"))
con.close()
