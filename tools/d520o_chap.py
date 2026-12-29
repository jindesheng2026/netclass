# -*- coding: utf-8 -*-
import sqlite3, os, json, re, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
TAG=re.compile(r"题型\s*[0-9一二三四五六七八九]|巩固训练|题组\s*[0-9一二三四五六七八九]|能力提升|拓展提升|基础过关|课堂练习|专项训练|随堂练习|课后作业|变式训练|拓展延伸|例题|👉|页\s*\d+|第\s*\d+\s*题|考点\s*\d")
# 章节号标题：尾部 数字.数字 开头
CHAP=re.compile(r"\s\d+(?:\.\d+)+\s*《?[一-龥][^【】]*》?\s*$")
def strip_tag(o):
    o=o or ""
    while True:
        m=TAG.search(o)
        if not m: break
        o=o[:m.start()].rstrip(" ：:，,、。.）)】")
    return o
rows=con.execute("""SELECT q.id,q.options FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='opt_resid' AND f.active=1 AND q.pickable=1""").fetchall()
chap=0; rows_chap=[]
for r in rows:
    try: opts=json.loads(r["options"] or "[]")
    except: opts=[]
    if not isinstance(opts,list): continue
    for o in opts:
        c=strip_tag(str(o or ""))
        if CHAP.search(c):
            chap+=1; rows_chap.append((r["id"],c)); break
print("剥栏目词后仍含章节标题残文:",chap)
for qid,c in rows_chap[:15]: print("  #%d | %s"%(qid,c[:44]))
con.close()
