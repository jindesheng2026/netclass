# -*- coding: utf-8 -*-
"""物理/化学 用同一套 D173 判据逐题体检，命中题标 txt_bad 并移出池"""
import sqlite3, json, re, time, sys, csv
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
RE_OP = re.compile(r'([+\-×÷])\s*(=|$|[，。；)）])|(^|[（(，,；;])\s*([+\-×÷=])\s*(?=[=+\-×÷]|$)')
BLEED = ("【思路","【分析","【解答","考点：","分析：","解答：","故选","思路点拨","点睛")
SOLUTION = re.compile(r'(故选|答案[：:]|解析[：:]|【分析】|【解答】)')

t0=time.time(); hits=[]; stat={}
for subj in ("物理","化学"):
    n=0; c={}
    for r in con.execute("""select q.id,q.qtype,q.stem,q.options from questions q join resources r
            on q.resource_id=r.id where r.subject=?""", (subj,)):
        n+=1
        stem=r["stem"] or ""
        try: opts=[str(x) for x in json.loads(r["options"])] if r["options"] else []
        except Exception: opts=[]
        optstr=" ".join(opts); fl=[]
        if ("根式" in stem or "根号" in stem) and "√" not in stem and "√" not in optstr: fl.append("根式无根号")
        if RE_OP.search(stem) or RE_OP.search(optstr): fl.append("运算符缺项")
        if r["qtype"]=="choice":
            if len(opts)<4: fl.append("选项不足4个")
            elif len(opts)>5: fl.append("选项多于5个")
            if any(len(o)>80 for o in opts) or any(b in optstr for b in BLEED): fl.append("选项粘连解析")
            if len(opts)>=4 and len(set(x.strip() for x in opts))<len(opts): fl.append("选项重复")
        if SOLUTION.search(stem): fl.append("题干混解析")
        if fl:
            fl=sorted(set(fl))
            for x in fl: c[x]=c.get(x,0)+1
            hits.append((subj, "|".join(fl), int(r["id"])))
    stat[subj]=(n,c)
for subj in ("物理","化学"):
    n,c=stat[subj]
    print("[%s] 共 %d 题，命中 %d" % (subj, n, sum(1 for h in hits if h[0]==subj)))
    for k,v in sorted(c.items(), key=lambda x:-x[1]): print("   %s: %d" % (k,v))
print("合计命中:", len(hits), "%.0fs"%(time.time()-t0))

with open(r"E:\jin\netclass\data\backup\_txtbad_pc_20261206.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["subject","flags","qid"]); w.writerows(hits)
con.executemany("update questions set txt_bad=1, txt_reason=?, pickable=0 where id=?", [(f,i) for _s,f,i in hits])
con.commit()
print("已标记移出池:", len(hits))
for subj in ("物理","化学"):
    print("[%s] 可组卷:" % subj, con.execute("""select count(*) from questions q join resources r on q.resource_id=r.id
       where r.subject=? and q.pickable=1""", (subj,)).fetchone()[0], "/ 总",
       con.execute("""select count(*) from questions q join resources r on q.resource_id=r.id
       where r.subject=?""", (subj,)).fetchone()[0])
print("全库可组卷:", con.execute("select count(*) from questions where pickable=1").fetchone()[0])
