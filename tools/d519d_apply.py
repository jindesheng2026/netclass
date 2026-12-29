# -*- coding: utf-8 -*-
# D519-D 答案标签/卷名剥离：DRY=1 复算；DRY=0 备份 _d518_bak + UPDATE answer + qa.save 留档标
import sqlite3, os, sys, re, time, csv, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db"); EXP=os.path.join(ROOT,"data","export")
DRY=os.environ.get("DRY","1")=="1"
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|练习\s*第|分层练习|真题|通关|百练|专项训练")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
IMG=re.compile(r"【IMG:[^】]+】")
RESID=re.compile(r"答案】|解析】|知识点】|难度】")

def clean(a):
    keep=[]
    for ln in (a or "").split("\n"):
        s=ln.strip()
        if not s: continue
        if TAG.search(s) or (PAGE.search(s) and PAPER.search(s)): continue
        keep.append(ln)
    body="\n".join(keep); body=RESID.sub("",body)
    return body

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

if DRY:
    con=sqlite3.connect(r"file:"+DB+"?mode=ro",uri=True)
else:
    con=sqlite3.connect(DB,timeout=120); con.execute("PRAGMA busy_timeout=300000")
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions WHERE pickable=1").fetchall()
good=[]; shell=0; paper=0; badbody=0
for r in rows:
    a=r["answer"] or ""
    if not (TAG.search(a) or (PAPER.search(a) and PAGE.search(a))): continue
    b=clean(a)
    t=IMG.sub("",b); t=re.sub(r"\s","",t)
    if len(t)<2: shell+=1; continue
    if TAG.search(b) or PAPER.search(b) or PAGE.search(b): paper+=1; continue
    if body_bad(b): badbody+=1; continue
    good.append((r,b))
print("剥离可修:",len(good)," 空壳:",shell," 卷名残留:",paper," 主体坏:",badbody)
os.makedirs(EXP,exist_ok=True)
with open(os.path.join(EXP,"d519d_answer_tag.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","qtype","answer_old","answer_new"])
    for r,b in good: w.writerow([r["id"],r["resource_id"],r["qtype"],(r["answer"] or ""),b])
if DRY: con.close(); sys.exit(0)

ts=time.strftime("%Y-%m-%d %H:%M:%S")
con.execute("""CREATE TABLE IF NOT EXISTS _d518_bak(id INTEGER, rid INTEGER, stem TEXT, answer TEXT,
               analysis TEXT, flag TEXT, ts TEXT)""")
findings=[]
for r,b in good:
    con.execute("INSERT INTO _d518_bak VALUES(?,?,?,?,?,?,?)",
                (r["id"],r["resource_id"],None,r["answer"],None,"answer_tag_trim",ts))
    con.execute("UPDATE questions SET answer=? WHERE id=?",(b,r["id"]))
    findings.append({"qid":r["id"],"rid":r["resource_id"],"flag":"answer_tag_trim","sev":0,
                     "detail":"答案尾部【知识点】/【难度】/卷名页码标签剥离，主体答案保留"})
qa.save(con,findings,source="d519d")
con.commit(); con.close()
print("已备份并剥离:",len(findings))
