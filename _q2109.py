import sys
sys.path.insert(0, r"E:\jin\netclass")
import db
with db.db() as c:
    c.execute("PRAGMA busy_timeout=900000")
    for qid in (2109740, 2145111):
        r = c.execute("""select q.id,q.resource_id,q.seq,q.qtype,q.stem,q.options,q.answer,q.analysis,q.images,
                                q.has_answer,q.pickable,r.name,r.path,r.ext
                         from questions q join resources r on r.id=q.resource_id where q.id=?""", (qid,)).fetchone()
        t = tuple(r)
        print("=" * 90)
        print("#%s  rid%s seq%s  qtype=%s  pickable=%s has_answer=%s" % (t[0], t[1], t[2], t[3], t[10], t[9]))
        print("卷:", t[11])
        print("路径:", t[12])
        print("\n--- STEM ---")
        print(t[4])
        print("\n--- OPTIONS ---")
        print(t[5])
        print("\n--- ANSWER ---")
        print(t[6])
        print("\n--- ANALYSIS ---")
        print((t[7] or "")[:1800])
        print("\n--- IMAGES ---", t[8])
