# -*- coding: utf-8 -*-
import sqlite3, os, sys, time, json
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900); c.execute("PRAGMA busy_timeout=900000")
qid=1786097
new={
 "stem":"如图,将△ABC绕点A顺时针旋转到△ADE的位置，且点D恰好落在AC边上，则下列结论不一定成立的是() 【IMG:p738083_004.png】",
 "options":json.dumps(["∠ABC=∠ADE","BC=DE","BC∥AE","AC平分∠BAE"],ensure_ascii=False),
 "answer":"C",
 "analysis":"∵将△ABC绕点A顺时针旋转到△ADE的位置，且点D恰好落在AC边上，∴∠ABC=∠ADE，BC=DE，∠BAC=∠CAE，∴AC平分∠BAE。结论BC∥AE不一定成立。故选C。",
 "images":json.dumps(["p738083_004.png"],ensure_ascii=False),
}
ts=time.strftime("%Y-%m-%d %H:%M:%S")
for f,v in new.items():
    c.execute(f"UPDATE questions SET {f}=? WHERE id=?",(v,qid))
    c.execute("UPDATE _r66_bak SET new=?,ts=? WHERE id=? AND field=?",(v,ts,qid,f))
c.commit()
# 复核
r=c.execute("SELECT stem,options,answer,analysis,images,has_answer,pickable,is_final FROM questions WHERE id=?",(qid,)).fetchone()
for f,v in zip(["stem","options","answer","analysis","images","ha","pk","fin"],r):
    print(f"{f}: {v}")
c.close()
