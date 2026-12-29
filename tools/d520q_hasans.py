# -*- coding: utf-8 -*-
import sqlite3, os, sys, collections, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,qtype,stem,options,answer,analysis,has_answer FROM questions WHERE pickable=1").fetchall()
sev=collections.defaultdict(list)
for r in rows:
    d=dict(r); d["_subject"]=smap.get(r["resource_id"],"")
    for flag,s,detail in qa.check_q(d):
        if flag=="stem_has_ans":
            sev[s].append((r["id"],r["resource_id"],r["qtype"],detail,r["stem"],r["answer"]))
for s in (0,1,2):
    print("sev%s 命中 %d"%(s,len(sev[s])))
print("\n=== sev2 明细归类 ===")
buck=collections.Counter()
brows=collections.defaultdict(list)
for x in sev[2]:
    d=x[3]
    if "空壳占位" in d: k="答案空壳占位"
    elif "符号塌陷残片" in d: k="符号塌陷残片"
    elif "括号未闭" in d: k="括号未闭"
    elif "坐标残片" in d: k="坐标残片"
    elif "比例式碎片" in d: k="比例式碎片"
    elif "连成一体" in d: k="与前文连成一体"
    elif "多处已填" in d: k="多处已填同一答案"
    elif "抄写/示范" in d: k="抄写示范类"
    else: k="其他"
    buck[k]+=1; brows[k].append(x)
for k,v in buck.most_common(): print("  %-14s %d"%(k,v))
for k in ["符号塌陷残片","括号未闭","坐标残片","比例式碎片","连成一体","多处已填同一答案","抄写/示范类","其他"]:
    print("\n--- %s 抽样 ---"%k)
    random.seed(7)
    for x in random.sample(brows[k],min(6,len(brows[k]))):
        print("  #%d [%s] 答:%s | 干:%s"%(x[0],x[2],(x[5] or "")[:16],(x[4] or "").replace("\n"," ")[:32]))
con.close()
