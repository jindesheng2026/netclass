# -*- coding: utf-8 -*-
"""遗留候选批量删除（拍板：DEL_CAND 2984 + REVIEW 141）。
从 _遗留盘点_三分类_20261218.csv 取 status=POOL 且 final∈{DEL_CAND,REVIEW}。
护栏：现存==在池、golden=0、豁免=0；answers 随题清理。备份 CSV+宽表→清九表→OUTDEL→物理删→回归。
用法 --dry|--apply"""
import sqlite3, csv, os, sys, datetime, collections
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
CSV=os.path.join(EXP,"_遗留盘点_三分类_20261218.csv")
APPLY="--apply" in sys.argv
EXEMPT={1203066,1202862,1048129,143400,807060}
REL={"quality_flags":"qid","qc_baseline":"qid","question_fp":"qid","manual_block":"qid",
     "q_issue_tags":"qid","q_report":"qid","question_clean_archive":"question_id",
     "golden_truth":"qid","answers":"question_id"}
REASON_MAP={"M1解析批量错配":"m1_ana_mismatch","§193分层复核":"d508_layer193","B15双遍":"b15_dup",
 "B06乱码":"b06_garbled","D510三角塌陷":"d510_trig","D511根式定义域":"d511_rad",
 "D508式子塌陷":"d508_frag","D512全图填空":"d512_fullimg"}
rows=list(csv.DictReader(open(CSV,encoding="utf-8-sig")))
sel=[x for x in rows if x["status"]=="POOL" and x["final"] in ("DEL_CAND","REVIEW")]
raw=[int(x["qid"]) for x in sel]
reason={int(x["qid"]):REASON_MAP.get(x["fams"].split(";")[0],"legacy") for x in sel}
print("台账选取在池",len(raw),"| 分类",dict(collections.Counter(x["final"] for x in sel)))
print("族分布",dict(collections.Counter(reason.values())))

con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB,uri=not APPLY,timeout=120)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
live={}
for i in range(0,len(raw),900):
    b=raw[i:i+900]; h=",".join("?" for _ in b)
    for r in con.execute(f"SELECT id,pickable FROM questions WHERE id IN ({h})",b): live[r["id"]]=r["pickable"]
IDS=[i for i in raw if live.get(i)==1]
miss=[i for i in raw if i not in live]
print("跨批已删/缺失",len(miss))
alive=pool=g=0; exempt=[i for i in IDS if i in EXEMPT]; ans_bind=[]
for i in range(0,len(IDS),900):
    b=IDS[i:i+900]; h=",".join("?" for _ in b)
    alive+=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})",b).fetchone()[0]
    pool+=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h}) AND pickable=1",b).fetchone()[0]
    g+=con.execute(f"SELECT count(*) FROM golden_truth WHERE qid IN ({h})",b).fetchone()[0]
    ans_bind+=[r[0] for r in con.execute(f"SELECT question_id FROM answers WHERE question_id IN ({h})",b)]
print("现存",alive,"在池",pool,"| golden",g,"answers",len(ans_bind),"豁免",exempt)
print("answers 绑定",ans_bind)
if alive!=len(IDS) or pool!=len(IDS) or g or exempt:
    print("中止：护栏不符，未写库"); con.close(); sys.exit(1)
for t,col in REL.items():
    n=con.execute(f"SELECT COUNT(*) FROM {t} WHERE {col} IN ({','.join('?' for _ in IDS)})",IDS).fetchone()[0]
    if n: print("  绑定",t,n)

stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak=os.path.join(EXP,f"legacy_del_bak_{stamp}.csv")
with open(bak,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp)
    w.writerow(["qid","rid","reason","族档","qtype","has_answer","stem","options","answer","analysis","images"])
    for q in IDS:
        d=con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                         FROM questions WHERE id=?""",(q,)).fetchone()
        if d:
            w.writerow([d[0],d[1],reason[q],next((x["sub"] for x in sel if int(x["qid"])==q),""),
                d[2],d[3],(d[4] or "").replace("\n"," "),(d[5] or "").replace("\n"," "),
                (d[6] or "").replace("\n"," "),(d[7] or "").replace("\n"," "),d[8] or ""])
print("备份 CSV",bak)
if not APPLY:
    print("DRY（未写库）"); con.close(); sys.exit(0)

now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _pool_del_bak_full(
    qid INTEGER, rid INTEGER, src TEXT, qtype TEXT, has_answer INTEGER,
    stem TEXT, options TEXT, answer TEXT, analysis TEXT, images TEXT, at TEXT)""")
for q in IDS:
    d=con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                     FROM questions WHERE id=?""",(q,)).fetchone()
    if not d: continue
    con.execute("""INSERT INTO _pool_del_bak_full VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (d[0],d[1],reason[q],d[2],d[3],d[4] or "",d[5] or "",d[6] or "",d[7] or "",d[8] or "",now))
con.commit()
for i in range(0,len(IDS),1000):
    b=IDS[i:i+1000]; h=",".join("?" for _ in b)
    for t,col in REL.items(): con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})",b)
con.commit()
for q in IDS:
    rid=con.execute("SELECT resource_id FROM questions WHERE id=?",(q,)).fetchone()
    rid=rid[0] if rid else None
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at)
                   VALUES(?,?,?,?,?,?,?)""",
        (q,rid,"OUTDEL","legacy_purge",f"遗留候选删除/{reason[q]}",2,now))
con.commit()
for i in range(0,len(IDS),1000):
    b=IDS[i:i+1000]; h=",".join("?" for _ in b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})",b)
con.commit()
left=0
for i in range(0,len(IDS),1000):
    b=IDS[i:i+1000]; h=",".join("?" for _ in b)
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
