# -*- coding: utf-8 -*-
import csv, sqlite3, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
rows=list(csv.DictReader(open(r"data\export\近方小图候选_20261216.csv",encoding="utf-8-sig")))
real=[x for x in rows if x["hint"]=="True" and x["独占"]=="True" and x["wmf公式"]=="False"]
# 最小尺寸边界样本
real.sort(key=lambda x:(int(x["w"]),int(x["h"])))
c=sqlite3.connect(r"data\app.db",timeout=900)
for x in real[:12]:
    r=c.execute("SELECT stem,options FROM questions WHERE id=?",(x["题id"],)).fetchone()
    st=((r[0] or "")+" | "+(r[1] or "")).replace("\n"," ")[:60]
    p=os.path.join("data","media",x["卷id"],x["文件"])
    print(f"#{x['题id']} {x['w']}x{x['h']} exists={os.path.exists(p)} {x['文件']} | {st}")
c.close()
