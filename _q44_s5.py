import sqlite3, re, csv
from collections import Counter
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("PRAGMA busy_timeout=900000")
IMG=re.compile(r"【IMG:([^】]+)】")
LB=re.compile("A．\\s*B．\\s*C．\\s*D．")
bk=set(r[0] for r in c.execute("select id from _q44_bak"))
rows=c.execute("select id,resource_id,seq,stem,options,answer,pickable from questions where options in ('[]','') and stem like '%【IMG:%' and pickable=1").fetchall()
hits=[r for r in rows if len(IMG.findall(r[3]))==4 and LB.search(r[3])]
print("池内 4 图同族:", len(hits))
print("其中已修(在bak):", len([h for h in hits if h[0] in bk]))
print("未修:", len([h for h in hits if h[0] not in bk]))
out=r"E:\jin\netclass\data\export\选项图堆题干_四图族池内_20261214.csv"
with open(out,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["题号","卷ID","题序","答案","已修","题干"])
    for h in hits: w.writerow([h[0],h[1],h[2],h[5],1 if h[0] in bk else 0,h[3][:220]])
print("写出:",out)
