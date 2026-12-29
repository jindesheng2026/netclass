# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, datetime
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
DB=os.path.join(ROOT,"data","app.db")
TAG=re.compile(r"【\s*(?:知识点|难度|解析|答案|考点|方法|题型|详解|思路|点拨)\s*】")
PAPER=re.compile(r"第[一二三四五六七八九十0-9]+章|提升卷|解析版|汇编|易错题|专题|期中|期末|月考|模拟|中考|分层练习|真题|通关|百练|专项训练|类题型突破|十大题型|新考法|考点专练|必刷|七年级|八年级|九年级|七上|七下|八上|八下|九上|九下|数学·|压轴题|^\s*[0-9]+\.[0-9]|【北师】|【人教版】")
PAGE=re.compile(r"页\s*第?\s*[0-9一二三四五六七八九十]*")
IMGLINE=re.compile(r"【IMG:[^】]+】")
PAGENUM=re.compile(r"^\s*[0-9]{1,3}\s*$")
SERIAL=re.compile(r"^\s*[0-9]{1,2}\s*[．.、]\s*$")
def junk(s):
    if not s.strip(): return True
    if TAG.search(s) or PAGE.search(s) or PAPER.search(s): return True
    if PAGENUM.match(s) or SERIAL.match(s): return True
    if IMGLINE.sub("",s).strip()=="": return True
    return False
def strip_tail(ans):
    lines=(ans or "").split("\n"); cut=len(lines)
    for i in range(len(lines)-1,-1,-1):
        if junk(lines[i]): cut=i
        else: break
    return "\n".join(lines[:cut])
ts=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
con=sqlite3.connect(DB, timeout=180000)
con.execute("PRAGMA busy_timeout=300000"); con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
findings=[]; bak=[]
for r in rows:
    a=r["answer"] or ""
    if not (TAG.search(a) or (PAPER.search(a) and PAGE.search(a))): continue
    b=strip_tail(a); na=qa._nz(b)
    if qa._ANSWER_SHELL_LBL.sub("",na).strip()=="": sub="答案剥标签/卷名后为空壳"
    elif qa._ANSWER_TAIL_FRAG.search(na) and not re.search(u"[0-9)）。°%]$",na): sub="答案残片"
    else: sub="答案尾部混卷名/页码/章节标题"
    findings.append({"qid":r["id"],"rid":r["resource_id"],"flag":"answer_relic_roll","sev":2,
                     "detail":sub+"（中段夹卷名不可靠剥尾，待回源重解析）"})
    bak.append((r["id"],r["resource_id"],r["stem"],r["answer"],r["analysis"],"d520l_roll",ts))
con.executemany("INSERT INTO _d518_bak(id,rid,stem,answer,analysis,flag,ts) VALUES(?,?,?,?,?,?,?)",bak)
qa.save(con,findings,source="d520l_roll")
con.commit()
os.makedirs(os.path.join(ROOT,"data","export"),exist_ok=True)
with open(os.path.join(ROOT,"data","export","d520l_roll.csv"),"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["qid","rid","answer"])
    for x in bak: w.writerow([x[0],x[1],x[3]])
print("挂 sev2 留档:",len(findings)," 在池复核:")
p=con.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1").fetchone()[0]
print("在池",p)
con.close()
