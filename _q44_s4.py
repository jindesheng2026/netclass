import sqlite3, re, json, csv
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("PRAGMA busy_timeout=900000")
IMG=re.compile(r"【IMG:([^】]+)】")
LB=re.compile("A．\\s*B．\\s*C．\\s*D．")
rows=c.execute("select id,resource_id,seq,stem,options,answer,pickable from questions where options in ('[]','') and stem like '%【IMG:%'").fetchall()
print("基础口径:", len(rows))
hits=[]
for r in rows:
    n=len(IMG.findall(r[3]))
    if n<2: continue
    if not LB.search(r[3]): continue
    hits.append(r)
print("Q29 命中:", len(hits))
from collections import Counter
cnt=Counter(len(IMG.findall(h[3])) for h in hits)
print("图数分布:", dict(sorted(cnt.items())))
pc=Counter(h[6] for h in hits); print("pickable:", dict(pc))
out=r"E:\jin\netclass\data\export\选项图堆题干_Q29存量_20261214.csv"
with open(out,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["题号","卷ID","题序","图数","答案","pickable","题干"])
    for h in hits: w.writerow([h[0],h[1],h[2],len(IMG.findall(h[3])),h[5],h[6],h[3][:200]])
print("写出:", out)
