# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
LETTER=re.compile(r'^[A-E]$')
OPT_MARK=re.compile(r'[A-E]\s*[．.、:：]')
by=[]
for r in rows:
    qt=r["qtype"]; a=IMG.sub("",qa._nz(r["answer"] or "")).strip()
    if qt in ("solve","fill","judge") and LETTER.match(a):
        try: opts=json.loads(r["options"] or "[]")
        except Exception: opts=[]
        if not (isinstance(opts,list) and len(opts)>=2): by.append(r)
mark=[]; nomark=[]
for r in by:
    n=len(OPT_MARK.findall(r["stem"] or ""))
    (mark if n>=2 else nomark).append(r)
print("options空+单字母答案:",len(by)," 题干选项标记>=2:",len(mark)," 无标记:",len(nomark))
# 无标记里：题干含图（选项图丢失）vs 纯文字填空错位
nomark_img=sum(1 for r in nomark if IMG.search(r["stem"] or ""))
print("  无标记 题干含图:",nomark_img," 纯文字:",len(nomark)-nomark_img)
random.seed(71)
print("\n--- 无标记纯文字抽样 ---")
for r in random.sample([x for x in nomark if not IMG.search(x["stem"] or "")],min(18,len([x for x in nomark if not IMG.search(x["stem"] or "")]))):
    print("#%d [%s] 答:[%s] %s"%(r["id"],r["qtype"],qa._nz(r["answer"]),(r["stem"] or "").replace("\n"," ")[:44]))
con.close()
