# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, json, csv, collections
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
ans_stat=collections.Counter(); keep=[]; drop=[]
for r in rows:
    o=opts(r["options"])
    if not o: continue
    bad=None
    for i,t in enumerate(o):
        t=str(t or ""); body=IMG.sub("",t).strip()
        m=TAIL.search(body)
        if not m: continue
        pre=body[:m.start()].strip()
        if len(pre)>=2 and not TAIL.search(pre): bad=("keep",i,t,pre)
        else: bad=("drop",i,t,body); break
    if not bad: continue
    ans=qa._nz(r["answer"])
    letter = bool(re.fullmatch(r'[A-D]{1,4}',ans))
    (keep if bad[0]=="keep" else drop).append(r)
    ans_stat[(bad[0],"有答案字母" if letter else ("空答案" if not ans else "答案异常"))]+=1
for k,v in sorted(ans_stat.items()): print(k,v)
print("\nkeep:",len(keep)," drop:",len(drop))
# 已有 active flag 情况
qids=[r["id"] for r in keep+drop]
if qids:
    ph=",".join("?"*len(qids))
    fl=con.execute("SELECT qid,flag FROM quality_flags WHERE qid IN (%s) AND active=1"%ph,qids).fetchall()
    print("已挂active flag:",len(fl))
    c=collections.Counter(x["flag"] for x in fl)
    for k,v in c.most_common(): print("  ",k,v)
con.close()
