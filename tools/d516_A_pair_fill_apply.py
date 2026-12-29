# -*- coding: utf-8 -*-
"""D516 A 类回填 apply：读 _d516_A回填最终.csv，只补 analysis，answer 原值不动。
护栏：golden/豁免/answers 绑定跳过；只更新在池(pickable=1)题。写库前备份原值到 data/_d516_A_pair_bak.json。
用法: python tools/d516_A_pair_fill_apply.py [--dry]
"""
import os, sys, csv, io, json, sqlite3, collections, datetime
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding='utf-8')
ROOT=r"E:\jin\netclass"; os.chdir(ROOT)
DB=os.path.join(ROOT,"data","app.db")
EXP=os.path.join(ROOT,"data","export")
BAK=os.path.join(ROOT,"data","_d516_A_pair_bak.json")
EXEMPT={1203066,1202862,1048129,143400,807060}
DRY="--dry" in sys.argv

rows=list(csv.DictReader(open(os.path.join(EXP,"_d516_A回填最终.csv"),encoding="utf-8-sig")))
con=sqlite3.connect(DB,timeout=180000); con.row_factory=sqlite3.Row
con.execute("PRAGMA busy_timeout=300000")
ids=[int(x["qid"]) for x in rows]
g=set(); a=set()
for i in range(0,len(ids),900):
    b=ids[i:i+900]; h=",".join("?"*len(b))
    for r in con.execute(f"SELECT qid FROM golden_truth WHERE qid IN ({h})",b): g.add(r["qid"])
    for r in con.execute(f"SELECT question_id FROM answers WHERE question_id IN ({h})",b): a.add(r["question_id"])

fill={int(x["qid"]):x["ana"] for x in rows}
todo=[]; skip=collections.Counter()
for qid in ids:
    if qid in g: skip["golden"]+=1; continue
    if qid in EXEMPT: skip["exempt"]+=1; continue
    if qid in a: skip["answers"]+=1; continue
    q=con.execute("SELECT id,pickable,analysis,answer,has_answer FROM questions WHERE id=?",(qid,)).fetchone()
    if not q: skip["gone"]+=1; continue
    if q["pickable"]!=1: skip["outpool"]+=1; continue
    todo.append((qid,fill[qid],q["analysis"],q["answer"],q["has_answer"]))

print("候选",len(ids),"| 待回填",len(todo),"| 跳过",dict(skip))
if DRY:
    print("[dry] 不写库。示例:")
    for qid,ana,old,ans,ha in todo[:3]:
        print(" qid",qid,"| 旧analysis:",(old or "")[:20],"| 新ana:",ana[:40].replace("\n"," "))
    con.close(); sys.exit(0)

bak={"ts":datetime.datetime.now().isoformat(),"items":[]}
n=0
for qid,ana,old,ans,ha in todo:
    bak["items"].append({"qid":qid,"analysis":old,"answer":ans,"has_answer":ha})
    con.execute("UPDATE questions SET analysis=?,has_answer=1 WHERE id=?",(ana,qid))
    n+=1
con.commit()
json.dump(bak,open(BAK,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print("已回填",n,"题；备份",BAK)
# 回归：回填题 analysis 非空计数
chk=con.execute("SELECT count(*) FROM questions WHERE id IN (%s) AND analysis<>'' AND analysis IS NOT NULL"%",".join("?"*len(ids)),ids).fetchone()[0]
print("回填后 analysis 非空",chk)
con.close()
