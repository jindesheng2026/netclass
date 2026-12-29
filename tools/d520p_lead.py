# -*- coding: utf-8 -*-
import sqlite3, os, re, random
ROOT=r"E:\jin\netclass"
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
LEAD=re.compile(r"^\s*(?:【\s*(答案|解答|解析|分析)\s*】|答案\s*[:：]|解答\s*[:：]|解\s*[:：]|答\s*[:：]|【\s*答案\s*】)\s*")
rows=con.execute("""SELECT q.id,q.qtype,q.stem,q.answer,q.analysis FROM quality_flags f JOIN questions q ON q.id=f.qid
  WHERE f.flag='answer_lead_shell' AND f.active=1 AND q.pickable=1""").fetchall()
has=[]; shell=[]
for r in rows:
    a=r["answer"] or ""
    rest=LEAD.sub("",a).strip()
    (has if rest else shell).append(r)
print("总",len(rows),"剥引导词后有值",len(has),"真空壳",len(shell))
for r in has[:12]:
    print("  有值 #%d 答:%r"%(r["id"],(r["answer"] or "")[:30]))
con.close()
