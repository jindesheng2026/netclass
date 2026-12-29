# -*- coding: utf-8 -*-
import sqlite3, csv, os
ROOT=r"E:\jin\netclass"; DB=os.path.join(ROOT,"data","app.db")
SRC=os.path.join(ROOT,"data","export","_r93_Ä新定义符号候选_20261216.csv")
OUT=os.path.join(ROOT,"data","export","_r96_Ä符号处置台账_20261216.csv")
rows=list(csv.DictReader(open(SRC,encoding="utf-8-sig")))
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()

DONE={"2220920":"已修：Ä→⊗，分段残文还原，参照范本#1838921；ans=A(15) 核对一致",
      "2220946":"已修：Ä→⊗，分段残文还原，参照范本#1838921；ans=A(15) 核对一致"}
OK={"1838921":"范本：库内已是⊗，无需改",
    "1876991":"已确认符号⊗（rid732802 例16）；答案残缺/不等式组丢失，未入池，待回源解析版补全后再换符号",
    "1877066":"已确认符号⊗（rid732802 例16）；答案残文(1)m/n(2)p(3)x 丢失，未入池，待回源解析版"}

out=[]
for r in rows:
    q=cur.execute("SELECT id,resource_id,seq,qtype,has_answer,pickable,is_final,stem,answer FROM questions WHERE id=?",(r["id"],)).fetchone()
    if not q:
        status="库内缺题"; note=""
    elif r["id"] in DONE: status,note="已回源修复",DONE[r["id"]]
    elif r["id"] in OK: status,note="已确认-待后续",OK[r["id"]]
    else:
        status="待回源"; note="需渲染原卷页图辨真符号（⊗/★/*/图形记号等），不可批量替换"
    out.append({"id":r["id"],"rid":q["resource_id"] if q else "","seq":q["seq"] if q else "",
        "qtype":q["qtype"] if q else "","field":r["field"],"has_answer":q["has_answer"] if q else "",
        "pickable":q["pickable"] if q else "","is_final":q["is_final"] if q else "",
        "answer":q["answer"] if q else "","状态":status,"备注":note})
cols=["id","rid","seq","qtype","field","has_answer","pickable","is_final","answer","状态","备注"]
with open(OUT,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader()
    for x in out: w.writerow(x)
import collections
c=collections.Counter(x["状态"] for x in out)
print("台账",len(out),dict(c))
print(OUT)
con.close()
