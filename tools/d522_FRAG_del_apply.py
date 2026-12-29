# -*- coding: utf-8 -*-
"""D522 FRAG 双重确证坏题删除链路。
输入 _d522_FRAG_最终分层_20261218.csv（决策=DEL）。
护栏：现存==在池、golden=0、豁免=0、answers=0、ans/ana 空。
备份 CSV + 库内 _pool_del_bak_full → 清九表 → OUTDEL 日志 → 物理删 → 回归。
用法 --dry | --apply"""
import sqlite3, csv, os, sys, datetime, collections
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
CSV=os.path.join(EXP,"_d522_FRAG_最终分层_20261218.csv")
APPLY="--apply" in sys.argv
EXEMPT={1203066,1202862,1048129,143400,807060}
REL={"quality_flags":"qid","qc_baseline":"qid","question_fp":"qid","manual_block":"qid",
     "q_issue_tags":"qid","q_report":"qid","question_clean_archive":"question_id",
     "golden_truth":"qid","answers":"question_id"}

rows=[x for x in csv.DictReader(open(CSV,encoding="utf-8-sig")) if x["决策"]=="DEL"]
raw=[int(x["qid"]) for x in rows]
reason={int(x["qid"]):"FRAG_"+x["qtype"] for x in rows}
print("台账 DEL",len(raw),"| 细分",dict(collections.Counter(x["qtype"] for x in rows)))

con=sqlite3.connect(DB if APPLY else "file:%s?mode=ro"%DB,uri=not APPLY,timeout=180000)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")

def q1(s): return con.execute(s).fetchone()[0]
print("删除前基线：总题",q1("SELECT count(*) FROM questions"),
      "在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "池外",q1("SELECT count(*) FROM questions WHERE pickable=0"),
      "golden",q1("SELECT count(*) FROM golden_truth"),
      "answers",q1("SELECT count(*) FROM answers"))

live={}
for i in range(0,len(raw),900):
    b=raw[i:i+900]; h=",".join("?"*len(b))
    for r in con.execute(f"SELECT id,pickable FROM questions WHERE id IN ({h})",b): live[r["id"]]=r["pickable"]
IDS=[i for i in raw if live.get(i)==1]
miss=[i for i in raw if i not in live]
print("跨批已删/缺失",len(miss),miss)

alive=pool=gold=0; exempt=[i for i in IDS if i in EXEMPT]; ans_bind=[]
for i in range(0,len(IDS),900):
    b=IDS[i:i+900]; h=",".join("?"*len(b))
    alive+=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h})",b).fetchone()[0]
    pool+=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({h}) AND pickable=1",b).fetchone()[0]
    gold+=con.execute(f"SELECT count(*) FROM golden_truth WHERE qid IN ({h})",b).fetchone()[0]
    ans_bind+=[r[0] for r in con.execute(f"SELECT question_id FROM answers WHERE question_id IN ({h})",b)]
nonempty=[r["id"] for r in con.execute(
    f"SELECT id FROM questions WHERE id IN ({','.join('?'*len(IDS))}) AND (answer<>'' OR analysis<>'')",IDS)]
print("现存",alive,"在池",pool,"| golden",gold,"answers",len(ans_bind),"豁免",exempt,"ans/ana非空",nonempty)
if alive!=len(IDS) or pool!=len(IDS) or gold or exempt or ans_bind or nonempty:
    print("中止：护栏不符，未写库"); con.close(); sys.exit(1)
for t,col in REL.items():
    n=con.execute(f"SELECT count(*) FROM {t} WHERE {col} IN ({','.join('?'*len(IDS))})",IDS).fetchone()[0]
    if n: print("  绑定",t,n)

stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak=os.path.join(EXP,f"d522_FRAG_del_bak_{stamp}.csv")
with open(bak,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp)
    w.writerow(["qid","rid","reason","qtype","has_answer","stem","options","answer","analysis","images"])
    for q in IDS:
        d=con.execute("""SELECT id,resource_id,qtype,has_answer,stem,options,answer,analysis,images
                         FROM questions WHERE id=?""",(q,)).fetchone()
        if d:
            w.writerow([d[0],d[1],reason[q],d[2],d[3],(d[4] or "").replace("\n"," "),
                (d[5] or "").replace("\n"," "),(d[6] or "").replace("\n"," "),(d[7] or "").replace("\n"," "),d[8] or ""])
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
        (q,rid,"OUTDEL","d522_FRAG",f"D522 FRAG 双重确证坏题删除/{reason[q]}",2,now))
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
print("删除后：总题",q1("SELECT count(*) FROM questions"),
      "在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "池外",q1("SELECT count(*) FROM questions WHERE pickable=0"),
      "golden",q1("SELECT count(*) FROM golden_truth"),
      "answers",q1("SELECT count(*) FROM answers"))
con.close()
