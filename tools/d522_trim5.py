# -*- coding: utf-8 -*-
"""D522 ⑦ 5 道地名+选项字母残留截尾：剥离 IMG 段外文本，保留 IMG。--dry|--apply"""
import sqlite3, csv, os, sys, re, json, datetime
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
APPLY="--apply" in sys.argv
IDS=[604157,604201,604156,604266,293098]
IMG=re.compile(r"【IMG:[^】]*】")
def trim(stem): return "\n".join(IMG.findall(stem or ""))
EXEMPT={1203066,1202862,1048129,143400,807060}
con=sqlite3.connect(DB if APPLY else r"file:%s?mode=ro"%DB,uri=not APPLY,timeout=180000)
con.row_factory=sqlite3.Row; con.execute("PRAGMA busy_timeout=300000")
plan=[]; bad=[]
for q in IDS:
    d=con.execute("SELECT id,resource_id,pickable,stem,answer,analysis,images FROM questions WHERE id=?",(q,)).fetchone()
    fl=[]
    if not d: fl.append("不存在")
    else:
        if d["pickable"]!=1: fl.append("池外")
        if q in EXEMPT: fl.append("豁免")
        if con.execute("SELECT count(*) FROM golden_truth WHERE qid=?",(q,)).fetchone()[0]: fl.append("golden")
        if con.execute("SELECT count(*) FROM answers WHERE question_id=?",(q,)).fetchone()[0]: fl.append("answers")
        # IMG 段与 images 字段一致
        if IMG.findall(d["stem"]) != [f"【IMG:{x}】" for x in json.loads(d["images"] or "[]")]: fl.append("IMG不符")
    if fl: bad.append((q,",".join(fl)))
    else: plan.append((q,d))
print("计划",len(plan),"异常",len(bad))
for b in bad: print(" ",b)
if bad: print("中止"); con.close(); sys.exit(1)
stamp=datetime.datetime.now().strftime("%Y%m%d_%H%M")
bak=os.path.join(EXP,f"d522_trim5_bak_{stamp}.csv")
with open(bak,"w",newline="",encoding="utf-8-sig") as fp:
    w=csv.writer(fp); w.writerow(["qid","rid","旧stem","新stem","answer","analysis"])
    for q,d in plan:
        w.writerow([q,d["resource_id"],d["stem"],trim(d["stem"]),d["answer"],(d["analysis"] or "").replace("\n"," ")])
print("备份",bak)
if not APPLY:
    for q,d in plan: print(q,repr(d["stem"]),"->",repr(trim(d["stem"])))
    print("DRY"); con.close(); sys.exit(0)
now=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
for q,d in plan:
    new=trim(d["stem"])
    con.execute("UPDATE questions SET stem=? WHERE id=?",(new,q))
    con.execute("""INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)""",
        (q,d["resource_id"],"STEM_TRIM","d522_TRIM5","地名/选项字母残留截尾，保留 IMG",2,now))
con.commit()
for q,d in plan:
    chk=con.execute("SELECT stem FROM questions WHERE id=?",(q,)).fetchone()
    print(q,repr(chk["stem"]))
con.close()
