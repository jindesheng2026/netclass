import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    print("池量:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
    print("stem 残留学年卷名:", c.execute("select count(*) from questions where pickable=1 and (stem like '%学年%' or stem like '%学年度%') and (stem like '%试卷%' or stem like '%试题%')").fetchone()[0])
    print("analysis 残留版权声明:", c.execute("select count(*) from questions where pickable=1 and analysis like '%声明%试题解析著作权%'").fetchone()[0])
    t = tuple(c.execute("select substr(stem,-30), substr(answer,1,40), resource_id from questions where id=2109740").fetchone())
    print("#2109740 stem尾:", repr(t[0]))
    print("#2109740 answer:", repr(t[1]))
    print("#2145111 stem:", repr(tuple(c.execute("select stem from questions where id=2145111").fetchone())[0]))
    for b in ("_q2109_bak", "_qname_bak", "_qcopy_bak"):
        print(b, c.execute("select count(*) from %s" % b).fetchone()[0])
