import os, sqlite3, sys
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db")
stem, ans = c.execute("SELECT stem, answer FROM questions WHERE id=1927688").fetchone()
with A.app.test_request_context("/"):
    html = A.render_q(stem, 736792, True)
import re
txt = re.sub(r"<[^>]+>", " ", html)
txt = re.sub(r"\s+", " ", txt)
print("渲染片段:", txt[:300])
print("含 500N:", "500N" in txt, "| 含 p = 500/S:", "500/S" in txt)
