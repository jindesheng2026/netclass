import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    rs = c.execute("select id,seq,answer from questions where pickable=1 and (answer like '%解答题（%' or answer like '%解答题(%') and (answer like '%小题%' or answer like '%满分%') limit 21").fetchall()
    for r in rs:
        t = tuple(r)
        print("#%s seq%s %r" % (t[0], t[1], (t[2] or "").replace("\n", " ⏎ ")[:120]))
