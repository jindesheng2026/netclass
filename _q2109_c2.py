import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in (2110092, 2109380):
        anl = c.execute("select analysis from questions where id=?", (qid,)).fetchone()[0]
        print("=" * 90)
        print("#%s  %d 字" % (qid, len(anl)))
        print(anl.replace("\n", " ⏎ "))
