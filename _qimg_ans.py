import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    n = c.execute("select count(*) from questions where pickable=1 and answer like '%解答题%' and answer like '%共%小题%'").fetchone()[0]
    print("answer 抓到章节标题形态:", n)
    for r in c.execute("select id,seq,answer from questions where pickable=1 and answer like '%解答题%' and answer like '%共%小题%' limit 6"):
        print("  #%s seq%s %r" % (tuple(r)[0], tuple(r)[1], tuple(r)[2][:40]))
