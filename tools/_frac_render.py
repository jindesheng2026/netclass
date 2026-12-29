# -*- coding: utf-8 -*-
"""渲染 1892640 看页面效果 + 截图"""
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
q = c.execute("SELECT id, resource_id, stem, answer FROM questions WHERE id=1892640").fetchone()
with A.app.test_request_context("/"):
    html = A.render_q(q["stem"], q["resource_id"])
print("stem HTML 长度", len(html), "裸标记", html.count("【IMG:"))
cli = A.app.test_client()
tid = c.execute("SELECT id FROM users WHERE role='teacher' ORDER BY id LIMIT 1").fetchone()["id"]
with cli.session_transaction() as s:
    s["uid"] = tid
r = cli.get("/q/1892640")
print("单题页状态", r.status_code)
page = r.get_data(as_text=True)
print("页长", len(page), "裸IMG", page.count("【IMG:"), "含 8/", "8/" in page, "含 4/3", "4/3" in page)
