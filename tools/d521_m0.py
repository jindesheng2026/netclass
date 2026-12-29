# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,answer,analysis,has_answer,stem FROM questions WHERE pickable=1 AND has_answer=0").fetchall()
def img(a): return re.findall(u"【IMG:[^】]*】",a or "")
def body(a):
    a=re.sub(u"【IMG:[^】]*】","",a or "")
    return re.sub(u"[\\s．。；,、/：:（）()【】\\-—_=＋+×÷°%²³]","",a).strip()
clean=[];frag=[];anl=[]
for r in rows:
    a=r["answer"] or ""
    b=body(a)
    if not b: frag.append(r); continue
    if re.search(u"解：|答：|证明：|∵|∴|根据|故答案为|本题|【分析|【解答|【点评",a): anl.append(r); continue
    clean.append(r)
print("ha=0 总数",len(rows))
print("干净可翻 ha=1:",len(clean))
print("解析串入(anl):",len(anl))
print("空壳/残片:",len(frag))
print("\nclean qtype",collections.Counter(x["qtype"] for x in clean))
random.seed(53)
print("\n--- clean 抽样 ---")
for x in random.sample(clean,min(12,len(clean))):
    print("  #%d [%s] 答:%s | 干:%s"%(x["id"],x["qtype"],(x["answer"] or "")[:20],(x["stem"] or "").replace("\n"," ")[:26]))
print("\n--- anl 抽样 ---")
for x in random.sample(anl,min(6,len(anl))):
    print("  #%d [%s] 答:%s"%(x["id"],x["qtype"],(x["answer"] or "")[:30]))
con.close()
