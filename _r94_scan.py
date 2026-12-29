# -*- coding: utf-8 -*-
import sqlite3, re, csv, os
DB=r"E:\jin\netclass\data\app.db"; OUT=r"E:\jin\netclass\data\export"
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
rows=cur.execute("SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.analysis,q.has_answer,q.pickable FROM questions q").fetchall()

noana=[]; ansimg=[]
for r in rows:
    ana=(r["analysis"] or "").strip()
    ans=(r["answer"] or "").strip()
    if not ana:
        noana.append((r["id"],r["resource_id"],r["seq"],r["qtype"],r["has_answer"],r["pickable"],(r["stem"] or "")[:50]))
    # 答案整图：去掉 IMG 标记/标点/空白后无文字
    txt=re.sub(r"【IMG:[^】]*】","",ans)
    txt=re.sub(r"[．。、，；：\s\.\-—_=＝]","",txt)
    if ans and not txt:
        ansimg.append((r["id"],r["resource_id"],r["seq"],r["qtype"],r["has_answer"],r["pickable"],ans[:40]))

os.makedirs(OUT,exist_ok=True)
p1=os.path.join(OUT,"_r94_解析空候选_20261216.csv")
with open(p1,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","resource_id","seq","qtype","has_answer","pickable","stem"])
    w.writerows(noana)
p2=os.path.join(OUT,"_r94_答案整图候选_20261216.csv")
with open(p2,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","resource_id","seq","qtype","has_answer","pickable","answer"])
    w.writerows(ansimg)

# 在池子集统计
noana_pool=[x for x in noana if x[4]==1 and x[5]==1]
ansimg_pool=[x for x in ansimg if x[4]==1 and x[5]==1]
print("解析空 全库:",len(noana)," 在池:",len(noana_pool))
print("答案整图 全库:",len(ansimg)," 在池:",len(ansimg_pool))
print("台账:",p1); print("台账:",p2)
con.close()
