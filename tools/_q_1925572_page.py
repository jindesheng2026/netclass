import os, sys, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT * FROM questions WHERE id=1925572").fetchone()
with A.app.test_request_context("/"):
    body = A.render_q(q["stem"], q["resource_id"], True)
print("渲染长度", len(body))
for ch in "¹£≠≤÷":
    print("  %s: %d" % (ch, body.count(ch)))
print(body[:600])
