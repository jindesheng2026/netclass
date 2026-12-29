import os, sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
for qid in (1931616, 1918958):
    q = c.execute("SELECT * FROM questions WHERE id=?", (qid,)).fetchone()
    with A.app.test_request_context("/"):
        body = A.render_q(q["stem"], q["resource_id"], True)
        bodya = A.render_q(q["analysis"], q["resource_id"], True)
    print("="*66)
    print("q%d ans=%r" % (qid, q["answer"]))
    import re
    print(" STEM:", re.sub(r"<[^>]+>", "", body)[:400].replace("\n"," "))
    print(" ANA :", re.sub(r"<[^>]+>", "", bodya)[:400].replace("\n"," "))
