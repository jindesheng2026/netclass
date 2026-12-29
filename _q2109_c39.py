import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for r in c.execute("select id,seq,analysis from questions where pickable=1 and analysis like '%声明%试题解析著作权%' limit 39").fetchall():
        t = tuple(r)
        i = t[2].find("声明")
        print("#%s seq%s  len%d  pos%d(%d%%)  %r" % (t[0], t[1], len(t[2]), i, int(100*i/len(t[2])), t[2][i:i+50]))
