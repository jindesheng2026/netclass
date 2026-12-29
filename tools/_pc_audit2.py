# -*- coding: utf-8 -*-
"""物理/化学 收紧版体检（先统计不改库）"""
import sqlite3, json, re, sys, random
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
RE_OP = re.compile(r'(?<=[\s（(，,；;])[+\-×÷](?=[\s=，。；)）]|$)|[+\-×÷]{2}|[+\-×÷]\s*[=]\s*[+\-×÷]')
BLEED=("【思路","【分析","【解答","考点：","分析：","解答：","故选","思路点拨","点睛","解：","答案：")
SOL = re.compile(r'(故选|答案[：:]|解析[：:]|【分析】|【解答】)')
tot={}; hits=[]
for subj in ("物理","化学"):
    n=0; c={}
    for r in con.execute("""select q.id,q.qtype,q.stem,q.options from questions q join resources r
            on q.resource_id=r.id where r.subject=?""", (subj,)):
        n+=1
        stem=r["stem"] or ""
        try: opts=[str(x) for x in json.loads(r["options"])] if r["options"] else []
        except Exception: opts=[]
        optstr=" ".join(opts); fl=[]
        if subj=="物理" and (RE_OP.search(stem) or RE_OP.search(optstr)): fl.append("运算符缺项")
        if r["qtype"]=="choice":
            if len(opts)<4: fl.append("选项不足4个")
            elif len(opts)>5: fl.append("选项多于5个")
            if any(b in optstr for b in BLEED) or any(len(o)>100 for o in opts): fl.append("选项粘连解析")
            if len(opts)>=4 and len(set(x.strip() for x in opts))<len(opts): fl.append("选项重复")
        if SOL.search(stem): fl.append("题干混解析")
        if fl:
            fl=sorted(set(fl))
            for x in fl: c[x]=c.get(x,0)+1
            hits.append((subj,"|".join(fl),int(r["id"])))
    tot[subj]=(n,c)
for subj in ("物理","化学"):
    n,c=tot[subj]
    print("[%s] %d 题，命中 %d" % (subj,n,sum(1 for h in hits if h[0]==subj)))
    for k,v in sorted(c.items(),key=lambda x:-x[1]): print("   %s: %d"%(k,v))
print("合计:", len(hits))
import csv
with open(r"E:\jin\netclass\data\backup\_pc_hits_20261206.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["subject","flags","qid"]); w.writerows(hits)
random.seed(3)
for subj,flag in (("物理","选项粘连解析"),("物理","运算符缺项"),("化学","选项粘连解析"),("化学","选项不足4个")):
    ids=[q for s,f,q in hits if s==subj and flag in f]
    print("==",subj,flag,len(ids))
    for qid in random.sample(ids, min(3,len(ids))):
        r=con.execute("select stem,options from questions where id=?", (qid,)).fetchone()
        o=json.loads(r["options"])
        print("  #%s %s"%(qid,(r["stem"] or "")[:44].replace("\n"," ")))
        for x in o: print("     -", str(x)[:60])
