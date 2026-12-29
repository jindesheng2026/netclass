# -*- coding: utf-8 -*-
# D521-J answer_relic_roll 残留复判：同行标签截断 + 整行剔除卷名页脚；可修剥尾，坏体留档
import sqlite3, os, sys, re, time, csv, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
DRY=os.environ.get("DRY","1")=="1"
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|分层练习|真题|通关|百练|专项训练|必刷|百题")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
IMG=re.compile(r"【IMG:([^】]+)】")
RESID=re.compile(r"答案】|解析】|知识点】|难度】")

def clean(a):
    keep=[]
    for ln in (a or "").split("\n"):
        s=ln.strip()
        if not s: continue
        if TAG.search(s):
            m=TAG.search(s)
            head=s[:m.start()].strip()
            if head: keep.append(head)   # 同行标签截断，留前段
            continue
        if PAGE.search(s) and PAPER.search(s): continue
        keep.append(ln)
    body="\n".join(keep); body=RESID.sub("",body)
    return body.strip()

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
    return 0

con=sqlite3.connect(r"file:"+DB+"?mode=ro",uri=True) if DRY else sqlite3.connect(DB,timeout=180000)
if not DRY: con.execute("PRAGMA busy_timeout=300000")
con.row_factory=sqlite3.Row
rows=con.execute("""SELECT q.id,q.resource_id,q.qtype,q.stem,q.answer FROM quality_flags f
JOIN questions q ON q.id=f.qid WHERE f.active=1 AND f.flag='answer_relic_roll'""").fetchall()
good=[]; shell=[]; paper=[]; badbody=[]; imgmiss=[]; stemlike=[]
KN_WORD=re.compile(u"定理|性质|综合|应用|面积|正负|判定|证明|计算|问题|三角形|全等|相似|勾股|方程|不等式|函数|线段|角|平行|四边形|等腰|等边|分式|根式|乘方|立方|平方|数轴|相反数|倒数|绝对值")
for r in rows:
    a=r["answer"] or ""; b=clean(a)
    t=IMG.sub("",b); t=re.sub(r"\s","",t)
    if len(t)<2: shell.append(r); continue
    if TAG.search(b) or PAPER.search(b) or PAGE.search(b): paper.append(r); continue
    if body_bad(b): badbody.append(r); continue
    # 开头悬空标点 / 结尾悬空运算符
    if re.match(r"^[：:，,、；;．。/（(【=+＋\-−×÷]",b) or re.search(r"[：:，,、；;（(【=+＋\-−×÷/]$",b):
        badbody.append(r); continue
    # 纯知识点残片：无数字/字母/运算符/图主体，只剩知识点中文短语
    has_body=re.search(r"[0-9A-Za-z°=＝+＋×÷∥⊂√\-−−]|【IMG",b)
    if not has_body and KN_WORD.search(b): shell.append(r); continue
    # 错位族：答案字段=题干/解析整段，交 ans_is_stem 复判，不并入剥尾
    d={"id":r["id"],"resource_id":r["resource_id"],"qtype":r["qtype"],"stem":r["stem"] or "","options":"","answer":b,"analysis":"","_subject":""}
    if any(x[0]=="ans_is_stem" for x in qa.check_q(d)): stemlike.append(r); continue
    sa=IMG.sub("",b); ss=IMG.sub("",r["stem"] or "")
    sa=re.sub(r"\s","",sa); ss=re.sub(r"\s","",ss)
    pref=0
    for k in range(min(12,len(sa),len(ss))):
        if sa[k]==ss[k]: pref+=1
    sim=pref/max(1,min(12,len(sa)))
    han=len(re.findall(u"[一-龥]",b))
    if sim>=0.5 or (han>10 and re.search(u"【解析】|【查阅|解：|答：|已知|求|如图|多少|设|证明|一种|学校|公园|水果|配制|老师|同学|长方形|正方形|水箱|公路|糖水|药水|观察|看图|怎样|怎么走|捆扎|打包|粉刷|蓄水池|沙坑|鱼缸|油箱|零件|彩带|礼盒|书",b)):
        stemlike.append(r); continue
    if han>10: stemlike.append(r); continue
    # IMG 落地核验
    miss=[f for f in IMG.findall(b) if not os.path.exists(os.path.join(ROOT,"data","media",str(r["resource_id"]),f))]
    if miss: imgmiss.append(r); continue
    good.append((r,b))
print("总",len(rows)," 可修剥尾",len(good)," 空壳/知识点残片",len(shell)," 卷名残留",len(paper)," 主体坏",len(badbody)," 图缺",len(imgmiss)," 串题错位",len(stemlike))
print("\n--- 可修抽样 ---")
for r,b in good[:15]: print("  #%d 新=%s"%(r["id"],repr(b[:60])))
print("\n--- 卷名残留抽样 ---")
for r in paper[:10]: print("  #%d ans=%s"%(r["id"],repr((r["answer"] or "")[:70])))
print("\n--- 主体坏抽样 ---")
for r in badbody[:10]: print("  #%d [%s] ans=%s"%(r["id"],r["qtype"],repr((r["answer"] or "")[:60])))
if DRY:
    os.makedirs(EXP,exist_ok=True)
    with open(os.path.join(EXP,"d521_roll_good.csv"),"w",newline="",encoding="utf-8-sig") as f:
        w=csv.writer(f); w.writerow(["qid","rid","qtype","answer_old","answer_new"])
        for r,b in good: w.writerow([r["id"],r["resource_id"],r["qtype"],r["answer"],b])
    con.close(); sys.exit(0)

import time
ts=time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _d518_bak(id INTEGER, rid INTEGER, stem TEXT, answer TEXT,
               analysis TEXT, flag TEXT, ts TEXT)""")
# 可修：备份 + 剥尾写回 + 挂 sev0 已修标
for r,b in good:
    con.execute("INSERT INTO _d518_bak VALUES(?,?,?,?,?,?,?)",
                (r["id"],r["resource_id"],None,r["answer"],None,"answer_tag_trim",ts))
    con.execute("UPDATE questions SET answer=? WHERE id=?",(b,r["id"]))
    con.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source,active)
    VALUES(?,?,?,?,?,?,?,1) ON CONFLICT(qid,flag) DO UPDATE SET sev=0,detail=excluded.detail,detected_at=excluded.detected_at,source=excluded.source,active=1""",
    (r["id"],r["resource_id"],"answer_tag_trim",0,"答案尾部【知识点】/【难度】标签与同行卷名截断，主体短答案保留","qa","d521-j"))
con.commit()
print("已备份剥尾写回",len(good))
con.close()
