# -*- coding: utf-8 -*-
"""教师视图下答案区是否真的显示（文字答案 + 图片答案各一）"""
import os, sys, json, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
t = c.execute("SELECT id FROM users WHERE role='teacher' ORDER BY id LIMIT 1").fetchone()["id"]
bk = json.load(open(r"data\backup\解析抽答案_20261207_220850.json", encoding="utf-8"))
recs = bk if isinstance(bk, list) else bk.get("rows", [])
txt = next(r for r in recs if "【" not in r["answer"] and len(r["answer"]) > 6)
img = next(r for r in recs if "【IMG:" in r["answer"])
cli = A.app.test_client()
with cli.session_transaction() as s:
    s["uid"] = t
for tag, r in (("文字", txt), ("图片", img)):
    page = cli.get("/paper/%s" % r["rid"]).get_data(as_text=True)
    probe = r["answer"][:6] if tag == "文字" else "答案"
    print(tag, "题", r["qid"], "卷", r["rid"], "答案现身", probe in page, "裸IMG", page.count("【IMG:"), "页长", len(page))
