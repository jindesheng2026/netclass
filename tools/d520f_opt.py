# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections, json
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
LETTER=re.compile(r'^[A-E]$')
by=[]
for r in rows:
    qt=r["qtype"]; a=IMG.sub("",qa._nz(r["answer"] or "")).strip()
    if qt in ("solve","fill","judge") and LETTER.match(a):
        by.append(r)
def opts_of(o):
    try:
        v=json.loads(o or "[]")
        return v if isinstance(v,list) else []
    except Exception: return []
full=[]; empty=[]
for r in by:
    op=opts_of(r["options"])
    (full if len(op)>=2 else empty).append(r)
print("单字母答案:",len(by)," options>=2:",len(full)," options空/不足:",len(empty))
# 题干含选项提示（下列/（）/正确的是）
OPT_HINT=re.compile(r'下列|正确的是|错误的是|（\s*）|\(\s*\)|哪一个|哪两项|说法正确|判断正确')
full_hint=sum(1 for r in full if OPT_HINT.search(r["stem"] or ""))
empty_hint=sum(1 for r in empty if OPT_HINT.search(r["stem"] or ""))
print("  仅标签错(options齐) 题干选择提示:",full_hint,"/",len(full))
print("  选项丢失(options空) 题干选择提示:",empty_hint,"/",len(empty))
random.seed(61)
print("\n--- options空 抽样 ---")
for r in random.sample(empty,min(18,len(empty))):
    print("#%d [%s] 答:[%s] opt=%s | %s"%(r["id"],r["qtype"],qa._nz(r["answer"]),r["options"][:30] if r["options"] else "[]",(r["stem"] or "").replace("\n"," ")[:36]))
con.close()
