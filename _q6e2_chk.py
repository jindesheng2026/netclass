import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    print("残留 考查目的/意图:", c.execute("select count(*) from questions where pickable=1 and (stem like '%考查目的%' or stem like '%考查意图%' or options like '%考查目的%' or options like '%考查意图%')").fetchone()[0])
    print("备份行数:", c.execute("select count(*) from _q6note_bak").fetchone()[0])
    print("池量:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
    for qid in (2153349, 2133733, 2132140):
        print(qid, c.execute("select pickable,length(stem) from questions where id=?", (qid,)).fetchone())
