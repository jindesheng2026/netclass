# -*- coding: utf-8 -*-
"""页面级验收：取备份里题数最多的一张卷，请求 /paper/<rid>，看该题是否还挂「待补答案」"""
import os, sys, json, collections, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
bk = json.load(open(r"data\backup\解析抽答案_20261207_220850.json", encoding="utf-8"))
recs = bk if isinstance(bk, list) else bk.get("rows", [])
cnt = collections.Counter(r["rid"] for r in recs)
rid, n = cnt.most_common(1)[0]
print("卷", rid, "本轮补答", n, "题")
cli = A.app.test_client()
r = cli.post("/login", data={"username": "web_t", "password": "zhycsz59"}, follow_redirects=True)
print("登录后长度", len(r.get_data(as_text=True)))
html = cli.get("/paper/%s" % rid).get_data(as_text=True)
print("页面长度", len(html), "待补答案出现", html.count("待补答案"), "裸IMG", html.count("【IMG:"))
c = sqlite3.connect(r"data/app.db")
left = c.execute("SELECT COUNT(*) FROM questions WHERE resource_id=? AND has_answer=0", (rid,)).fetchone()[0]
print("该卷仍无答案题", left)
