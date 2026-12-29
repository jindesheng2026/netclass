import os, sys, re, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT * FROM questions WHERE id=1410534").fetchone()
with A.app.test_request_context("/"):
    s = A.render_q(q["stem"], q["resource_id"], True)
    a = A.render_q(q["answer"], q["resource_id"], True)
print("STEM HTML:", s)
print("ANA  HTML:", a)
