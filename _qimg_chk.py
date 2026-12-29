import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    n = c.execute("select count(*) from questions where pickable=1 and (answer like '%解答题（%' or answer like '%解答题(%') and (answer like '%小题%' or answer like '%满分%')").fetchone()[0]
    print("残留 答案含解答题标题:", n)
    print("备份 _qans2_bak:", c.execute("select count(*) from _qans2_bak").fetchone()[0])
    print("池量:", c.execute("select count(*) from questions where pickable=1").fetchone()[0])
    print("有答案题:", c.execute("select count(*) from questions where pickable=1 and has_answer=1").fetchone()[0])
    print("#2246981:", c.execute("select answer,images from questions where id=2246981").fetchone()[0])
