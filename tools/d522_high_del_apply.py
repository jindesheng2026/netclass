# -*- coding: utf-8 -*-
"""D522 ⑤⑥ 缺答案留档题出池：⑥ 29 道高风险 KEEP + 1182280 题干残缺缺图。备份->清九表->OUTDEL->物理删->回归。--dry|--apply"""
import sqlite3, csv, os, sys, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
APPLY="--apply" in sys.argv
EXEMPT={1203066,1202862,1048129,143400,807060}
REL={"quality_flags":"qid","qc_baseline":"qid","question_fp":"qid","manual_block":"qid",
 "q_issue_tags":"qid","q_report":"qid","question_clean_archive":"question_id",
 "golden_truth":"qid","answers":"question_id"}
# 读清单
rows=list(csv.DictReader(open(os.path.join(EXP,"_d522_⑤⑥_删除清单_20261218.csv"),encoding="utf-8-sig")))
IDS=[int(r["qid"]) for r in rows]
REASON={int(r["qid"]):("TRIM_DEL" if int(r["qid"])==1182280 else "HIGH_KEEP") for r in rows}
con=sqlite3.connect(DB if APPLY else r"file:%s?mode=ro"%DB,uri=not APPLY,timeout=180000)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
def q1(s): return con.execute(s).fetchone()[0]
print("删除前：总",q1("SELECT count(*) FROM questions"),"在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "golden",q1("SELECT count(*) FROM golden_truth"),"answers",q1("SELECT count(*) FROM answers"))
live={}
for i in range(0,len(IDS),500):
    b=IDS[i:i+500]; h=",".join("?"*len(b))
    for r in con.execute(f"SELECT id,pickable FROM questions WHERE id IN ({h})",b): live[r["id"]]=r["pickable"]
IDS=[i for i in IDS if live.get(i)==1]
pool=len(IDS)
gold=con.execute(f"SELECT count(*) FROM golden_truth WHERE qid IN ({','.join('?'*len(IDS))})",IDS).fetchone()[0]
ans=con.execute(f"SELECT count(*) FROM answers WHERE question_id IN ({','.join('?'*len(IDS))})",IDS).fetchone()[0]
ex=[i for i in IDS if i in EXEMPT]
ne=[r["id"] for r in con.execute(f"SELECT id FROM questions WHERE id IN ({','.join('?'*len(IDS))}) AND (answer<>'' OR analysis<>'')",IDS)]
print("现存",len(IDS),"在池",pool,"golden",gold,"answers",ans,"豁免",ex,"ans/ana非空",ne)
if len(IDS)!=30 or pool!=len(IDS) or gold or ans or ex or ne:
    print("中止：护栏不符"); con.close(); sys.exit(1)
stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak=os.path.join(EXP,f"d522_high_del_bak_{stamp}.csv")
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
for i in range(0,len(IDS),1000):
    b=IDS[i:i+1000]; h=",".join("?" for _ in b)
    for t,col in REL.items(): con.execute(f"DELETE FROM {t} WHERE {col} IN ({h})",b)
con.commit()
for q in IDS:
    rid=con.execute("SELECT resource_id FROM questions WHERE id=?",(q,)).fetchone()
    rid=rid[0] if rid else None
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (q,rid,"OUTDEL","d522_HIGH","缺答案留档高风险/残缺题出池",2,now))
con.commit()
for i in range(0,len(IDS),1000):
    b=IDS[i:i+1000]; h=",".join("?" for _ in b)
    con.execute(f"DELETE FROM questions WHERE id IN ({h})",b)
con.commit()
left=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({','.join('?'*len(IDS))})",IDS).fetchone()[0]
print("DEL 残留",left)
for t,col in REL.items():
    dang=con.execute(f"SELECT count(*) FROM {t} WHERE NOT EXISTS (SELECT 1 FROM questions q WHERE q.id={t}.{col})").fetchone()[0]
    if dang: print("  孤儿",t,dang)
print("删除后：总",q1("SELECT count(*) FROM questions"),"在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "golden",q1("SELECT count(*) FROM golden_truth"),"answers",q1("SELECT count(*) FROM answers"))
con.close()
