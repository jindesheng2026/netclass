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
clean=[]; unit=[]; frag=[]
for r in rows:
    a=(r["answer"] or "").strip()
    if not a or IMG.search(a): continue
    lines=[x.strip() for x in a.split("\n") if x.strip()]
    if not lines: continue
    if not PAGELINE.match(lines[-1]): continue
    body="\n".join(lines[:-1]).strip()
    nb=IMG.sub("",body).strip()
    if len(nb)<2: frag.append((r,body,a)); continue
    # 单位页：剥后主体是 数字+页 形态的残留另判；这里主体已无尾页行
    if FRAG.search(nb) and not re.search(r'[0-9)）。°%]$',nb): frag.append((r,body,a)); continue
    clean.append((r,body,a))
print("尾页码行可剥:",len(clean)," 主体残片:",len(frag))
random.seed(7)
for r,body,a in random.sample(clean,min(22,len(clean))):
    print("\n#%d [%s] 原:[%s] 剥后:[%s]"%(r["id"],r["qtype"],a[:22],body[:22]))
    print("  干:",(r["stem"] or "").replace("\n"," ")[:38])
con.close()
