# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
active_bad={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
old_sev1={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=0 AND sev=1")}
rows=con.execute("SELECT id,resource_id,qtype,answer,analysis,stem,options FROM questions WHERE pickable=1 AND has_answer=0").fetchall()
IMG=re.compile(u"【IMG:([^】]*)】"); TAG=re.compile(u"^\\s*【(知识点|考点|难度|专题|详解|解答|分析|点评|方法|思路|点拨|标注)")
ANL=re.compile(u"解：|答：|证明：|∵|∴|根据|故答案为|本题|点评|【分析|【解答|【详解")
STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
for r in rows:
    a=r["answer"] or ""; b=body(a)
    if not b or r["id"] in active_bad or r["id"] in old_sev1: continue
    if TAG.match(a) or ANL.search(a): continue
    if IMG.sub("",a).strip()=="": continue
    if r["qtype"] in ("judge","choice"):
        ok = re.match(u"^(√|×|对|错|正确|错误|T|F|true|false)$",b,re.I) if r["qtype"]=="judge" else re.match(u"^[A-G]$",b)
        print(" #%d [%s] 答:%s 标记=%s | 干:%s"%(r["id"],r["qtype"],r["answer"],"可翻" if ok else "存疑",(r["stem"] or "").replace("\n"," ")[:30]))
con.close()
