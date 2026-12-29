# -*- coding: utf-8 -*-
"""用教师账号看 /q_view 一题，确认答案区显示"""
import os, sys, json, collections, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
t = c.execute("SELECT id,username,role FROM users WHERE role='teacher' ORDER BY id LIMIT 5").fetchall()
print([(x["username"], x["role"]) for x in t])
bk = json.load(open(r"data\backup\解析抽答案_20261207_220850.json", encoding="utf-8"))
recs = bk if isinstance(bk, list) else bk.get("rows", [])
qid = recs[0]["qid"]
cli = A.app.test_client()
# 走登录态直接设置 session，避免改密码
with cli.session_transaction() as s:
    s["uid"] = t[0]["id"] if t else 1
html = cli.get("/q/%s" % qid).get_data(as_text=True) if False else ""
r = cli.get("/paper/%s" % recs[0]["rid"]).get_data(as_text=True)
print("教师看卷页 长度", len(r), "有答案徽标", r.count(">有答案<"), "待补徽标", r.count(">待补答案<"))
