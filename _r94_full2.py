# -*- coding: utf-8 -*-
import sqlite3, os, json
DB=r"E:\jin\netclass\data\app.db"; MED=r"E:\jin\netclass\data\media"
pairs=[("1271974",25038,1094181),("1272093",25046,1094494),("1282443",26589,1122940),
       ("1292774",27646,1292818),("1288704",27266,1288726),("1288704",27267,1205529)]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
for qid,brid,cid in pairs:
    c=cur.execute("SELECT id,resource_id,analysis,images FROM questions WHERE id=?",(cid,)).fetchone()
    imgs=json.loads(c["images"] or "[]")
    d=os.path.join(MED,str(brid))
    miss=[f for f in imgs if not os.path.exists(os.path.join(d,f))]
    print("="*95)
    print(f"副本 #{cid} rid={brid} 图{len(imgs)} 缺{len(miss)}")
    print("解析全文:\n",c["analysis"])
# #1696682 答案图
r=cur.execute("SELECT id,answer,images FROM questions WHERE id=?",("1696682",)).fetchone()
print("="*95); print("#1696682 答案:",r["answer"],"images:",r["images"])
con.close()
