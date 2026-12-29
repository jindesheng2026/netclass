# -*- coding: utf-8 -*-
import csv, sqlite3, os, sys, random
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
rows=list(csv.DictReader(open(r"data\export\近方小图候选_20261216.csv",encoding="utf-8-sig")))
real=[x for x in rows if x["hint"]=="True" and x["独占"]=="True" and x["wmf公式"]=="False"]
print("real:",len(real))
# 尺寸分布
from collections import Counter
cw=Counter(); ch=Counter()
for x in real:
    cw[int(int(x["w"])//20*20)]+=1; ch[int(int(x["h"])//20*20)]+=1
print("w桶:",dict(sorted(cw.items())))
print("h桶:",dict(sorted(ch.items())))
# 连库取题干摘要
c=sqlite3.connect(r"data\app.db",timeout=900)
byid={}
for x in real:
    byid.setdefault(x["题id"],x)
ids=list(byid.keys())
random.seed(7); samp=random.sample(ids,24)
for qid in samp:
    r=c.execute("SELECT stem FROM questions WHERE id=?",(qid,)).fetchone()
    st=(r[0] or "").replace("\n"," ")[:70]
    x=byid[qid]
    print(f"#{qid} rid{x['卷id']} {x['w']}x{x['h']} {x['文件']} | {st}")
c.close()
