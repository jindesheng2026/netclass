# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, collections, csv, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
def nz(s): return (s or "").strip()
def norm_op(op):
    try:
        v=json.loads(nz(op))
        if isinstance(v,list): return tuple(x.strip() for x in v)
    except Exception: pass
    return tuple(re.split(r'[；;]',nz(op)))
def key(st,op):
    return (nz(st).replace(" ","").replace("\n",""), nz(op).replace(" ","").replace("\n",""))
rows=con.execute("SELECT id,resource_id,stem,answer,analysis,options FROM questions WHERE pickable=1").fetchall()
g=collections.defaultdict(list)
for r in rows:
    k=key(r["stem"],r["options"])
    if len(k[0])<12: continue
    g[(r["resource_id"],k)].append(r)
def score(r):
    s=0
    if nz(r["answer"]): s+=2
    if len(nz(r["analysis"]))>=30: s+=2
    if nz(r["options"]): s+=1
    return s

drops=[]; op_mismatch=[]
for (rid,k),rs in g.items():
    if len(rs)<2: continue
    rs.sort(key=score,reverse=True)
    keep=rs[0]; kop=norm_op(keep["options"])
    for dup in rs[1:]:
        mop=norm_op(dup["options"])
        same = (kop==mop)
        if not same: op_mismatch.append((dup["id"],rid,keep["id"]))
        drops.append({"qid":dup["id"],"rid":rid,"keep":keep["id"],"score_d":score(dup),"score_k":score(keep),
                      "op_same":same,"stem":nz(dup["stem"])[:60].replace("\n"," ")})
print("副本总数:",len(drops)," options不一致:",len(op_mismatch)," options一致:",len(drops)-len(op_mismatch))
os.makedirs(os.path.join(ROOT,"data","export"),exist_ok=True)
with open(os.path.join(ROOT,"data","export","d518_dup_r12.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","keep","score_d","score_k","op_same","stem"])
    for d in drops:
        w.writerow([d["qid"],d["rid"],d["keep"],d["score_d"],d["score_k"],int(d["op_same"]),d["stem"]])
print("清单 -> d518_dup_r12.csv")
for x in op_mismatch[:15]: print("  选项不一致:",x)
con.close()
