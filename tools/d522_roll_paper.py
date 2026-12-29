# -*- coding: utf-8 -*-
# D522 answer_relic_roll 卷名桶细分：剥卷名/页脚/知识点行后，body_bad 全套护栏过滤
import sqlite3, os, sys, re, csv
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|分层练习|真题|通关|百练|专项训练|必刷|百题|综合测试")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
IMG=re.compile(r"【IMG:([^】]+)】")
KNLINE=re.compile(r"【\s*(?:知识点|难度|考点)\s*】")
CMP_ONLY=re.compile(r"^[=/÷×+\-−．。、\s/（）()]+$")

def strip_paper(a):
    keep=[]
    for ln in (a or "").split("\n"):
        s=ln.strip()
        if not s: continue
        if TAG.search(s):
            m=TAG.search(s); head=s[:m.start()].strip()
            if head: keep.append(head)
            continue
        if PAGE.search(s) and PAPER.search(s): continue
        if KNLINE.search(s) and len(IMG.sub("",s).strip())<=12: continue
        keep.append(ln)
    return "\n".join(keep).strip()

def body_bad(b):
    na=qa._nz(b)
    if not na or na in qa._ANS_GENERIC: return 1
    if not qa._ANSWER_SHELL_LBL.sub("",na).strip(): return 1
    if qa._ANSWER_TAIL_FRAG.search(na) and not re.search(u"[0-9)）。°%]$",na): return 1
    if na.count("(")+na.count("（")!=na.count(")")+na.count("）"): return 1
    cm=qa._ANS_COORD_FRAG.match(na)
    if cm and (not cm.group(1) or not cm.group(2)): return 1
    if qa._ANS_RATIO_FRAG.match(na.strip()): return 1
    if len(na)<=1: return 1
    if CMP_ONLY.match(na): return 1
    if re.match(r"^[：:，,、；;．。/（(【=+＋\-−×÷]",b) or re.search(r"[：:，,、；;（(【=+＋\-−×÷/]$",b): return 1
    return 0

con=sqlite3.connect(r"file:"+DB+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag='answer_relic_roll'""").fetchall()
good=[]; keepbad=[]; stemlike=[]
for r in rows:
    b=strip_paper(r["answer"])
    t=IMG.sub("",b); t=re.sub(r"\s","",t)
    if len(t)<2: keepbad.append((r,b)); continue
    if body_bad(b): keepbad.append((r,b)); continue
    d={"id":r["id"],"resource_id":r["resource_id"],"qtype":r["qtype"],"stem":r["stem"] or "","options":"","answer":b,"analysis":"","_subject":""}
    if any(x[0]=="ans_is_stem" for x in qa.check_q(d)): stemlike.append((r,b)); continue
    han=len(re.findall(u"[一-龥]",b))
    sa=IMG.sub("",b); ss=IMG.sub("",r["stem"] or "")
    sa=re.sub(r"\s","",sa); ss=re.sub(r"\s","",ss)
    pref=sum(1 for k in range(min(12,len(sa),len(ss))) if sa[k]==ss[k])
    sim=pref/max(1,min(12,len(sa)))
    if sim>=0.5 or han>10: stemlike.append((r,b)); continue
    miss=[f for f in IMG.findall(b) if not os.path.exists(os.path.join(ROOT,"data","media",str(r["resource_id"]),f))]
    if miss: keepbad.append((r,b)); continue
    good.append((r,b))
print("总",len(rows)," 剥卷名后可修",len(good)," 仍坏/空壳",len(keepbad)," 题干副本错位",len(stemlike))
print("\n--- 可修抽样 ---")
for r,b in good[:25]: print("  #%d [%s] %s"%(r["id"],r["qtype"],repr(b[:55])))
os.makedirs(EXP,exist_ok=True)
with open(os.path.join(EXP,"d522_roll_paper_good.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","qtype","answer_old","answer_new"])
    for r,b in good: w.writerow([r["id"],r["resource_id"],r["qtype"],r["answer"],b])
con.close()
