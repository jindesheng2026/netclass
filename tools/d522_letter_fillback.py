# -*- coding: utf-8 -*-
"""D522 LETTER 42 道选择题答案回填：配对解析版同题答案字母印证。
备份原值 -> UPDATE answer/has_answer=1 -> q_review_log ANS_FILLBACK。--dry|--apply"""
import sqlite3, csv, os, sys, re, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
APPLY="--apply" in sys.argv
PLAN=os.path.join(EXP,"_d522_LETER_回填清单_20261218.csv")
EXEMPT={1203066,1202862,1048129,143400,807060}
plan=[(int(r["qid"]),r["answer"]) for r in csv.DictReader(open(PLAN,encoding="utf-8-sig"))]
con=sqlite3.connect(DB if APPLY else r"file:%s?mode=ro"%DB,uri=not APPLY,timeout=180000)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
def q1(s): return con.execute(s).fetchone()[0]
print("回填前：总",q1("SELECT count(*) FROM questions"),"在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "golden",q1("SELECT count(*) FROM golden_truth"),"answers",q1("SELECT count(*) FROM answers"))
# 护栏
good=[]; bad=[]
for q,ans in plan:
    d=con.execute("SELECT id,resource_id,pickable,answer,analysis,has_answer,stem,options,images FROM questions WHERE id=?",(q,)).fetchone()
    fl=[]
    if not d: fl.append("不存在")
    else:
        if d["pickable"]!=1: fl.append("池外")
        if (d["answer"] or "").strip(): fl.append("ans非空")
        if q in EXEMPT: fl.append("豁免")
        if con.execute("SELECT count(*) FROM golden_truth WHERE qid=?",(q,)).fetchone()[0]: fl.append("golden")
        if con.execute("SELECT count(*) FROM answers WHERE question_id=?",(q,)).fetchone()[0]: fl.append("answers")
    if not re.fullmatch(r"[A-D]",ans): fl.append("答案非法")
    if fl: bad.append((q,",".join(fl)))
    else: good.append((q,ans,d))
print("计划",len(plan),"护栏异常",len(bad))
for b in bad: print(" ",b)
if bad:
    print("中止：护栏不符"); con.close(); sys.exit(1)
stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak=os.path.join(EXP,f"d522_letter_fillback_bak_{stamp}.csv")
with open(bak,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp); w.writerow(["qid","rid","旧answer","旧has_answer","新answer","stem","options","analysis","images"])
    for q,ans,d in good:
        w.writerow([q,d["resource_id"],d["answer"],d["has_answer"],ans,(d["stem"] or "").replace("\n"," "),
                    d["options"] or "",(d["analysis"] or "").replace("\n"," "),d["images"] or ""])
print("备份",bak)
if not APPLY:
    print("DRY"); con.close(); sys.exit(0)
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for q,ans,d in good:
    con.execute("UPDATE questions SET answer=?, has_answer=1 WHERE id=?",(ans,q))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (q,d["resource_id"],"ANS_FILLBACK","d522_LETTER",f"配对解析版回填选择答案 {ans}",2,now))
con.commit()
filled=con.execute(f"SELECT count(*) FROM questions WHERE id IN ({','.join('?'*len(good))}) AND answer<>''",[g[0] for g in good]).fetchone()[0]
print("已回填",filled,"/",len(good))
print("回填后：总",q1("SELECT count(*) FROM questions"),"在池",q1("SELECT count(*) FROM questions WHERE pickable=1"),
      "golden",q1("SELECT count(*) FROM golden_truth"),"answers",q1("SELECT count(*) FROM answers"))
con.close()
