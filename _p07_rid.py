# -*- coding: utf-8 -*-
import sqlite3, os, csv
from collections import Counter, defaultdict
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
data={}
with open(r"data\export\_p07_分流_20261216.csv",encoding="utf-8-sig") as f:
    for x in csv.DictReader(f): data[int(x['id'])]=x
ids=list(data)
ph=",".join("?"*len(ids))
lib={r['id']:r for r in c.execute(f"SELECT id,resource_id,answer FROM questions WHERE id IN ({ph})",ids)}
res={r['id']:r for r in c.execute("SELECT id,name,path,ext FROM resources")}

by_rid=defaultdict(lambda:Counter())
for qid,x in data.items():
    by_rid[x['rid']][x['bucket']]+=1

rows=[]
for rid,cnt in by_rid.items():
    tot=sum(cnt.values())
    r=res.get(int(rid))
    rows.append((tot,rid,cnt['clean_candidate'],cnt['manual'],cnt['rebuild'],
                 (r['name'] if r else "?")))
rows.sort(reverse=True)
print("涉及卷数:",len(rows))
print("\n=== Top 20 卷 ===")
for tot,rid,cl,mn,rb,name in rows[:20]:
    print(f"{tot:4d} rid {rid} clean {cl} manual {mn} rebuild {rb}  {name[:46]}")

# 全库按 ext
ext=Counter()
for rid in by_rid:
    r=res.get(int(rid))
    ext[r['ext'] if r else "?"]+=1
print("\n源文件类型:",dict(ext))
c.close()
