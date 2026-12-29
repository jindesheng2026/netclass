# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,qtype,answer,analysis FROM questions WHERE pickable=1 AND has_answer=0").fetchall()
IMG=re.compile(u"【IMG:[^】]*】"); TAG=re.compile(u"^\\s*【(知识点|考点|难度|专题|详解|解答|分析|点评|方法|思路|点拨|标注)")
ANL=re.compile(u"解：|答：|证明：|∵|∴|根据|故答案为|本题|点评|【分析|【解答|【详解")
STRIP=re.compile(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³√]")
def body(a): return STRIP.sub("",IMG.sub("",a or "")).strip()
active={x[0] for x in con.execute("SELECT qid FROM quality_flags WHERE active=1")}
hold=[];by=collections.Counter();covered=0
for r in rows:
    a=r["answer"] or ""; b=body(a)
    if not b: continue
    if IMG.sub("",a).strip()=="": continue
    if TAG.match(a) or ANL.search(a): continue
    if a.count("(")+a.count("（")!=a.count(")")+a.count("）"): continue
    if r["qtype"] in ("fill","solve"):
        if r["id"] in active: covered+=1; continue
        hold.append((r["id"],r["qtype"],b[:20])); by[r["qtype"]]+=1
print("fill/solve 有值待复核",len(hold)," 已挂active标",covered)
print("按题型",dict(by))
for x in hold[:6]: print("  #%d [%s] %s"%x)
con.close()
