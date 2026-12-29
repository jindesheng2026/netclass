# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,answer,analysis,has_answer,stem FROM questions WHERE pickable=1 AND has_answer=0").fetchall()
def body(a):
    a=re.sub(u"【IMG:[^】]*】","",a or "")
    return re.sub(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³]","",a).strip()
clean=[]
for r in rows:
    if body(r["answer"]): clean.append(r["id"])
ph=",".join("?"*len(clean))
fl=collections.Counter()
for r in con.execute("SELECT flag,sev,active FROM quality_flags WHERE qid IN (%s)"%ph,clean):
    fl[(r["flag"],r["sev"],r["active"])]+=1
print("clean n=",len(clean))
for k,n in fl.most_common(20): print("  ",k,n)
# 挂了 active 主动清空标 的数量
act=set(x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1 AND flag IN ('answer_nulled','answer_lead_shell','analysis_shell','stem_answer_shell')") )
print("其中挂主动清空/空壳 active 标:",sum(1 for i in clean if i in act))
con.close()
