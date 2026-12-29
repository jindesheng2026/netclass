# -*- coding: utf-8 -*-
import sqlite3, os, json, re
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"题型\s*[0-9一二三四五六七八九]|巩固训练|题组\s*[0-9一二三四五六七八九]|能力提升|拓展提升|基础过关|课堂练习|专项训练|随堂练习|课后作业|变式训练|拓展延伸|例题|👉|页\s*\d+|第\s*\d+\s*题|考点\s*\d")
CHAP=re.compile(r"\s\d+(?:[.．·]\d+)+\s*《?[一-龥][^【】《》]*》?\s*$")
def strip_opt(o):
    o=o or ""
    for _ in range(3):
        m=TAG.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        m=CHAP.search(o)
        if m: o=o[:m.start()].rstrip(" ：:，,、。.）)】"); continue
        break
    return o
for qid in (589146,607733,607747,589117):
    r=con.execute("SELECT options FROM questions WHERE id=?",(qid,)).fetchone()
    opts=json.loads(r["options"])
    print("#%d"%qid)
    for o in opts:
        print("  旧:%s\n  新:%s"%(o,strip_opt(o)))
con.close()
