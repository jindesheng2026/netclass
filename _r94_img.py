# -*- coding: utf-8 -*-
import sqlite3, json, os, glob
DB=r"E:\jin\netclass\data\app.db"
MED=r"E:\jin\netclass\data\media"
ids=["1680999","1968281","1271974","1272093","1282443","1292774","1291840","1846805","1864612","1968495","1288704"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()
for i in ids:
    r=cur.execute("SELECT q.id,q.resource_id,q.images,r.path,r.name FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?",(i,)).fetchone()
    if not r: continue
    rid=r["resource_id"]; d=os.path.join(MED,str(rid))
    imgs=json.loads(r["images"] or "[]")
    miss=[f for f in imgs if not os.path.exists(os.path.join(d,f))]
    # 同目录找解析/答案版
    src=r["path"] or ""; sdir=os.path.dirname(src); base=os.path.splitext(os.path.basename(src))[0]
    sib=[]
    if os.path.isdir(sdir):
        for f in os.listdir(sdir):
            if f and os.path.splitext(f)[0]!=base and ("解析" in f or "答案" in f or "教师" in f):
                sib.append(f)
    print(f"#{r['id']} rid={rid} 图{len(imgs)}张 缺{len(miss)} {miss if miss else ''}")
    if sib: print("    同目录解析/答案版:", sib[:4])
con.close()
