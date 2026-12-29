import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in (2193282, 1721504, 2182417, 2163108, 1734002):
        r = c.execute("select id,seq,stem,answer,analysis from questions where id=?", (qid,)).fetchone()
        t = tuple(r)
        print("=" * 88)
        print("#%s seq%s  stem%d字  ans%d字  anl%d字" % (t[0], t[1], len(t[2] or ""), len(t[3] or ""), len(t[4] or "")))
        print("STEM:", (t[2] or "").replace("\n", " ⏎ ")[:180])
        print("ANS :", (t[3] or "").replace("\n", " ⏎ ")[:260])
        print("ANL :", (t[4] or "").replace("\n", " ⏎ ")[:160])
