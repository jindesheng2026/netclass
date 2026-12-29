# -*- coding: utf-8 -*-
import csv, os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
rows=list(csv.DictReader(open(r"data\export\题段切分缺陷候选_20261216.csv",encoding="utf-8-sig")))
d=[x for x in rows if x["信号"]=="D_末尾混小节段名"]
print("D:",len(d),"含1786102:",any(x['题id']=='1786102' for x in d))
for x in d[:10]:
    print(f"#{x['题id']} rid{x['卷id']} {x['截']}")
c=sqlite3.connect(r"data\app.db",timeout=900)
r=c.execute("SELECT answer,analysis FROM questions WHERE id=1786102").fetchone()
print("1786102 ans尾:",repr((r[0] or '')[-30:]),"ana:",repr((r[1] or '')[:20]))
c.close()
