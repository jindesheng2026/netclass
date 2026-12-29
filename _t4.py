import sqlite3, re
c=sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("PRAGMA busy_timeout=900000")
IMG=re.compile(r"【IMG:([^】]+)】")
LB=re.compile("A．\\s*B．\\s*C．\\s*D．")
rows=c.execute("select id,resource_id,seq,stem,options,answer,pickable from questions where options in ('[]','') and stem like '%【IMG:%' and pickable=1").fetchall()
hits=[r for r in rows if len(IMG.findall(r[3]))>=2 and LB.search(r[3])]
print("池内命中:", len(hits))
import collections
by=collections.defaultdict(list)
for h in hits: by[len(IMG.findall(h[3]))].append(h)
for n in sorted(by):
    print("="*70, "图数", n, "共", len(by[n]))
    for h in by[n][:2]:
        print(h[0], h[1], "seq", h[2], "答案", repr(h[5]))
        tail=h[3][-260:]
        print(repr(tail))
