# -*- coding: utf-8 -*-
import sqlite3, os, re, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
PRE=re.compile(r"^\s*(?:【\s*答案\s*】|答案\s*[:：]|答\s*[:：])\s*")
rows=con.execute("""SELECT q.id,q.answer FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='answer_tag_trim' AND f.active=1 AND q.pickable=1""").fetchall()
npre=0; empty=0; vals=[]
for r in rows:
    a=r["answer"] or ""
    m=PRE.match(a)
    if m:
        npre+=1
        rest=a[m.end():].strip()
        if not rest: empty+=1
        vals.append((r["id"],a,rest))
print("总",len(rows),"前缀命中",npre,"剥后空",empty)
random.seed(233)
for qid,a,rest in random.sample(vals,12):
    print("  #%d 旧:%r -> 新:%r"%(qid,a[:24],rest[:24]))
con.close()
