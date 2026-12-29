# -*- coding: utf-8 -*-
# D520-A 尾残文全量核验：主体可截断 vs 不可截断
import sqlite3, os, sys, re, json, csv, random
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
IMG=qa.IMG_RE
TAIL=re.compile(r'巩固训练|课堂练习|专项训练|随堂练习|课后作业|变式训练|知识要点|要点梳理|例题讲解|基础过关|能力提升练?|拓展延伸|题组[一二三四五六七八九十\d]|题型[一二三四五六七八九十\d]|例题')
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1 AND qtype IN ('choice','multi')").fetchall()
def opts(op):
    try:
        o=json.loads(op); return o if isinstance(o,list) else []
    except Exception: return []

keep=[]; drop=[]
for r in rows:
    o=opts(r["options"])
    if not o: continue
    bad=None
    for i,t in enumerate(o):
        t=str(t or ""); body=IMG.sub("",t).strip()
        m=TAIL.search(body)
        if not m: continue
        pre=body[:m.start()].strip()
        if len(pre)>=2 and not TAIL.search(pre):
            bad=("keep",i,t)
        else:
            bad=("drop",i,t); break
    if bad:
        (keep if bad[0]=="keep" else drop).append((r,bad[1],bad[2]))

print("可截断(主体>=2字):",len(keep))
print("不可截断(残文占满):",len(drop))
random.seed(11)
def show(tag,lst):
    print("\n==== %s %d ===="%(tag,min(12,len(lst))))
    for r,i,t in random.sample(lst,min(12,len(lst))):
        print("\n#%d 选%d 答:[%s]"%(r["id"],i,qa._nz(r["answer"])[:8]))
        print("  干:",(r["stem"] or "").replace("\n"," ")[:30])
        print("  选:",t[:88])
show("不可截断",drop)
show("可截断",keep)

out=os.path.join(ROOT,"data","export","d520a_tail_keep.csv")
with open(out,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","seq","answer","stem","options"])
    for r,i,t in keep:
        w.writerow([r["id"],r["resource_id"],r["seq"],r["answer"],(r["stem"] or "").replace("\n"," "),t])
print("\n导出:",out)
con.close()
