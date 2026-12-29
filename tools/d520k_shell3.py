# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
smap={r[0]:(r[1] or "") for r in con.execute("SELECT id,subject FROM resources")}
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
SHELL=qa._ANSWER_SHELL_LBL
PAIR=re.compile(r"[（(]\s*0*([0-9]+)\s*[）)]")
CIRC=re.compile(r"[①②③④⑤⑥⑦⑧⑨⑩]")
shell=[]; optseq=[]
for r in rows:
    q={"id":r["id"],"resource_id":r["resource_id"],"seq":r["seq"],"qtype":r["qtype"],
       "stem":r["stem"],"options":r["options"],"answer":r["answer"],"analysis":r["analysis"],
       "_subject":smap.get(r["resource_id"],"")}
    for flag,sev,detail in qa.check_q(q):
        if flag=="stem_has_ans" and "空壳占位" in detail:
            an=r["answer"] or ""
            nums=sorted(set(int(x) for x in PAIR.findall(an)))
            circ=len(set(CIRC.findall(an)))
            consec = nums==list(range(1,len(nums)+1)) and len(nums)>=1
            jump = (not consec and len(nums)>=2) or circ>=2
            if jump: optseq.append((r,an))
            else: shell.append(r)
print("纯空壳(连续小问标号/标点):",len(shell)," 跳号多选(误报):",len(optseq))
# 纯空壳再按解析长/答案图分
def animg(a): return "【IMG:" in (a or "")
by=collections.Counter()
sh=[]
for r in shell:
    al=len(r["analysis"] or "")
    k="答案图" if animg(r["answer"]) else ("解析空" if al==0 else ("解析<60" if al<60 else "解析≥60"))
    by[k]+=1; sh.append((r,k,al))
print("纯空壳细分:",dict(by))
random.seed(41)
print("\n解析空样例:")
for r,k,al in random.sample([x for x in sh if x[1]=="解析空"],10): print("  #%d [%s] 答:[%s]"%(r["id"],r["qtype"],(r["answer"] or "")[:16]))
print("\n解析≥60样例:")
for r,k,al in random.sample([x for x in sh if x[1]=="解析≥60"],10): print("  #%d [%s] 析长%d 答:[%s]"%(r["id"],r["qtype"],al,(r["answer"] or "")[:16]))
con.close()
