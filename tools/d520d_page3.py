# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, random, collections
ROOT=r"E:\jin\netclass"; sys.path.insert(0,ROOT)
import qa
con=sqlite3.connect(r"file:"+os.path.join(ROOT,"data","app.db")+"?mode=ro",uri=True)
con.row_factory=sqlite3.Row
rows=con.execute("SELECT id,resource_id,seq,qtype,stem,options,answer,analysis FROM questions WHERE pickable=1").fetchall()
IMG=qa.IMG_RE
PAGELINE=re.compile(r'^\s*(第\s*\d+\s*页\s*共\s*\d+\s*页|页)\s*$')
FRAG=qa._ANSWER_TAIL_FRAG
# 空小问骨架：(1) 后紧跟逗号/分号/句号/空；连续逗号
EMPTY_SUB=re.compile(r'[(（]\s*[1-9]\s*[)）]\s*[，,；;。.]|，\s*，|；\s*；')
clean=[]; frag=[]
for r in rows:
    a=(r["answer"] or "").strip()
    if not a or IMG.search(a): continue
    lines=[x.strip() for x in a.split("\n") if x.strip()]
    if not lines or not PAGELINE.match(lines[-1]): continue
    body="\n".join(lines[:-1]).strip(); nb=IMG.sub("",body).strip()
    bad=False
    if len(nb)<2: bad=True
    elif FRAG.search(nb) and not re.search(r'[0-9)）。°%]$',nb): bad=True
    elif EMPTY_SUB.search(nb): bad=True
    # 结尾半截：尾字是中文且无句读/数字结尾，保守放行已知完整词——不做强判
    (frag if bad else clean).append((r,body,a))
print("安全可剥:",len(clean)," 主体残片留档:",len(frag))
random.seed(11)
for r,body,a in random.sample(clean,min(22,len(clean))):
    print("\n#%d [%s] 剥后:[%s]"%(r["id"],r["qtype"],body[:26]))
con.close()
