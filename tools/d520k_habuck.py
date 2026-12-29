# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
buck=collections.Counter(); samples=collections.defaultdict(list)
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"],
       "_subject":smap.get(r["resource_id"],"")}
    for flag,sev,detail in qa.check_q(q):
        if flag=="stem_has_ans" and sev==2:
            if "空壳占位" in detail: k="空壳占位"
            elif "坐标残片" in detail: k="坐标残片"
            elif "比例式碎片" in detail: k="比例碎片"
            elif "括号未闭" in detail: k="括号未闭"
            elif "符号塌陷残片" in detail: k="符号残片"
            elif "多处已填" in detail: k="填空已填"
            elif "抄写" in detail: k="抄写示范"
            elif "连成一体" in detail: k="连成一体"
            else: k="其他"
            buck[k]+=1
            if len(samples[k])<6: samples[k].append((r["id"],(r["answer"] or "")[:22]))
for k,v in buck.most_common():
    print(k,v)
    for x in samples[k]: print("    ",x)
con.close()
