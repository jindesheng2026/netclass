import os, sys, re, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
ids = [r[0] for r in c.execute("SELECT id FROM questions WHERE images IS NOT NULL AND images<>'' AND images<>'[]' ORDER BY RANDOM() LIMIT 120").fetchall()]
n = 0
with A.app.test_request_context("/"):
    for qid in ids:
        q = c.execute("SELECT stem, resource_id FROM questions WHERE id=?", (qid,)).fetchone()
        h = A.render_q(q["stem"] or "", q["resource_id"])
        if 'display:block' in h:
            n += 1
            print("#%s 卷%s | %s" % (qid, q["resource_id"], re.sub(r"<[^>]+>", " ", h)[:150].replace("\n", " ")))
            if n >= 6:
                break
