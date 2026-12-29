# -*- coding: utf-8 -*-
"""D522 高风险 2233690 答案回填：配对答案版 ans='3' + 方程 (m-3)x=-2 无解 ⟺ m=3 印证。
备份原值 -> UPDATE answer/has_answer -> q_review_log。--dry|--apply"""
import sqlite3, csv, os, sys, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
QID=2233690; NEWANS="3"
APPLY="--apply" in sys.argv
con=sqlite3.connect(DB if APPLY else r"file:%s?mode=ro"%DB,uri=not APPLY,timeout=180000)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
r=con.execute("SELECT * FROM questions WHERE id=?",(QID,)).fetchone()
if not r: print("缺失"); con.close(); sys.exit(1)
print(f"旧: ans={r['answer']!r} has_ans={r['has_answer']} | stem={(r['stem'] or '')[:40]!r}")
if (r["answer"] or "").strip():
    print("已有答案，中止"); con.close(); sys.exit(1)
stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak=os.path.join(EXP,f"d522_high_fillback_bak_{stamp}.csv")
with open(bak,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp); w.writerow(["qid","rid","旧answer","旧has_answer","新answer","stem","options","analysis","images"])
    w.writerow([r["id"],r["resource_id"],r["answer"],r["has_answer"],NEWANS,(r["stem"] or "").replace("\n"," "),
                r["options"] or "",(r["analysis"] or "").replace("\n"," "),r["images"] or ""])
print("备份",bak)
if not APPLY:
    print("DRY"); con.close(); sys.exit(0)
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?",(NEWANS,QID))
con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
    (QID,r["resource_id"],"ANS_FILLBACK","d522_high",f"配对答案版回填 m=3（方程 (m-3)x=-2 无解）",2,now))
con.commit()
chk=con.execute("SELECT answer,has_answer FROM questions WHERE id=?",(QID,)).fetchone()
print("复核",dict(chk))
con.close()
