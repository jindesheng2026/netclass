# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
SHELL=getattr(qa,"_ANSWER_SHELL_LBL")
CIRC=re.compile(r"[①②③④⑤⑥⑦⑧⑨⑩]")
PAIR=re.compile(r"[（(]\s*[0-9]+\s*[）)]")
shell=[]; optseq=[]; other=[]
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"],
       "_subject":smap.get(r["resource_id"],"")}
    for flag,sev,detail in qa.check_q(q):
        if flag=="stem_has_ans" and "空壳占位" in detail:
            an=r["answer"] or ""
            circ=CIRC.findall(an); pairs=PAIR.findall(an)
            rest=SHELL.sub("",an)
            rest=re.sub(r"[①②③④⑤⑥⑦⑧⑨⑩（(）)0-9\s．。,，、;；:：/\-_]","",rest)
            if len(set(pairs))>=2 or len(set(circ))>=2: optseq.append(r)
            elif rest.strip(): other.append((r,an))
            else: shell.append(r)
print("纯空壳:",len(shell)," 多选序号答案(误报):",len(optseq)," 残留其他:",len(other))
random.seed(31)
print("\n多选序号样例:")
for r in random.sample(optseq,min(10,len(optseq))): print("  #%d [%s] 答:[%s]"%(r["id"],r["qtype"],(r["answer"] or "")[:20]))
print("\n残留其他样例:")
for r,an in random.sample(other,min(12,len(other))): print("  #%d [%s] 答:[%s]"%(r["id"],r["qtype"],an[:22]))
con.close()
