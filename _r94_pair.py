# -*- coding: utf-8 -*-
import sqlite3, os
DB=r"E:\jin\netclass\data\app.db"
ids=["1271974","1272093","1282443","1292774","1864612","1968495","1288704","1696682"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row
cur=con.cursor()
for i in ids:
    r=cur.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.analysis,r.path,r.name FROM questions q LEFT JOIN resources r ON r.id=q.resource_id WHERE q.id=?""",(i,)).fetchone()
    if not r: print("#",i,"不存在"); continue
    src=r["path"] or ""; sdir=os.path.dirname(src); base=os.path.splitext(os.path.basename(src))[0]
    sib=[]
    if os.path.isdir(sdir):
        for f in os.listdir(sdir):
            b=os.path.splitext(f)[0]
            if b!=base and ("解析" in f or "答案" in f or "教师" in f):
                # 只留同专题/同卷名相近的
                sib.append(f)
    print("="*90)
    print(f"#{r['id']} rid={r['resource_id']} seq={r['seq']} {r['qtype']} 解析空={not (r['analysis'] or '').strip()}")
    print("源卷:",r["name"])
    print("题干:",(r["stem"] or "")[:80].replace("\n"," "))
    print("答案:",(r["answer"] or "")[:60].replace("\n"," "))
    if sib: print("同目录解析/答案版:")
    for s in sib[:6]: print("   -",s)
con.close()
