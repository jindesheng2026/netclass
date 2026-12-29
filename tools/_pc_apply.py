# -*- coding: utf-8 -*-
"""物理/化学 收紧版落库：去掉破折号误判，改 txt_bad 并移出池"""
import sqlite3, json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
RE_OP = re.compile(r'(?<=[\s（(，,；;])[+\-×÷](?=[\s=，。；)）]|$)|[+\-×÷]\s*[=]\s*[+\-×÷]')
BLEED=("【思路","【分析","【解答","考点：","分析：","解答：","故选","思路点拨","点睛","解：","答案：")
SOL = re.compile(r'(故选|答案[：:]|解析[：:]|【分析】|【解答】)')
hits=[]; stat={}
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
            hits.append(("|".join(fl), int(r["id"])))
    stat[subj]=(n,c,sum(1 for _f,i in hits))
con.executemany("update questions set txt_bad=1, txt_reason=?, pickable=0 where id=?",
                [(f,i) for f,i in hits])
con.commit()
print("落库:", len(hits))
for subj in ("物理","化学"):
    print("[%s] 可组卷 %d / 总 %d" % (subj,
        con.execute("""select count(*) from questions q join resources r on q.resource_id=r.id
           where r.subject=? and q.pickable=1""",(subj,)).fetchone()[0],
        con.execute("""select count(*) from questions q join resources r on q.resource_id=r.id
           where r.subject=?""",(subj,)).fetchone()[0]))
print("全库可组卷:", con.execute("select count(*) from questions where pickable=1").fetchone()[0])
print("txt_bad:", con.execute("select count(*) from questions where txt_bad=1").fetchone()[0])
import csv
with open(r"E:\jin\netclass\data\backup\_txtbad_pc_final_20261206.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["flags","qid"]); w.writerows(hits)
