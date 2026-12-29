# -*- coding: utf-8 -*-
import sqlite3, os, sys, re
ROOT=r"E:\jin\netclass"; MEDIA=os.path.join(ROOT,"data","media")
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IMG=re.compile(r"【IMG:([^】]*)】")
for qid in (1707151,1706543,1707473,874621,2112797):
    r=con.execute("SELECT id,resource_id,stem,answer,analysis FROM questions WHERE id=?",(qid,)).fetchone()
    print("\n#%d rid=%s"%(r["id"],r["resource_id"]))
    print("  题干IMG:",IMG.findall(r["stem"] or ""))
    print("  答案IMG:",IMG.findall(r["answer"] or "")," 答案原文:",(r["answer"] or "")[:40])
    d=os.path.join(MEDIA,str(r["resource_id"]))
    if os.path.isdir(d):
        fs=sorted(os.listdir(d))
        print("  媒体文件数:",len(fs)," 样例:",fs[:6])
    else:
        print("  媒体目录不存在")
con.close()
