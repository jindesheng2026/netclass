# -*- coding: utf-8 -*-
import os, re, sqlite3, sys
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db")
stem, ans = c.execute("SELECT stem, answer FROM questions WHERE id=1257286").fetchone()
with A.app.test_request_context("/"):
    html = A.render_q(stem, 16892, True)
txt = re.sub(r"<[^>]+>", " ", html)
txt = re.sub(r"\s+", " ", txt)
print("题干渲染:", txt[:200])
print("原方程无解出现:", ("原方程无解" in txt) or ("无解" in txt))
