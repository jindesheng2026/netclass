# -*- coding: utf-8 -*-
import sqlite3, os, re, json
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
ids=[2105118,2123933,2123934,2126443,2123937,2171544]
TAG=re.compile(r"题型\s*[一二三四五六七八九十0-9]+|巩固训练|基础过关|课堂练习|专项训练|随堂练习|课后作业|变式训练|能力提升|拓展提升|例题|第\s*\d+\s*题|\d{2,3}．已知")
def strip(o):
    for _ in range(3):
        m=TAG.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        break
    return o
for i in ids:
    r=con.execute("SELECT options FROM questions WHERE id=?",(i,)).fetchone()
    opts=json.loads(r["options"])
    print("#%d"%i)
    for o in opts:
        print("   -%s -> %s"%(repr(o[:60]),repr(strip(o)[:40])))
con.close()
