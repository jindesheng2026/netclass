# -*- coding: utf-8 -*-
"""精确验收：该卷页面里每题的徽标状态 vs 库里 has_answer"""
import os, sys, re, json, collections, sqlite3
os.chdir(r"E:\jin\netclass"); sys.path.insert(0, r"E:\jin\netclass")
import app as A
bk = json.load(open(r"data\backup\解析抽答案_20261207_220850.json", encoding="utf-8"))
recs = bk if isinstance(bk, list) else bk.get("rows", [])
cnt = collections.Counter(r["rid"] for r in recs)
rid = cnt.most_common(1)[0][0]
back = {r["qid"] for r in recs if r["rid"] == rid}
cli = A.app.test_client()
cli.post("/login", data={"username": "web_t", "password": "zhycsz59"}, follow_redirects=True)
html = cli.get("/paper/%s" % rid).get_data(as_text=True)
print("页长", len(html), " 有答案徽标", html.count(">有答案<"), " 待补徽标", html.count(">待补答案<"))
c = sqlite3.connect(r"data/app.db")
for qid in sorted(back)[:6]:
    ha = c.execute("SELECT has_answer FROM questions WHERE id=?", (qid,)).fetchone()[0]
    # 该题是否在页面上、是否直接出现答案文本
    anstxt = c.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or ""
    key = anstxt.replace("【IMG:", "")[:12]
    print("题", qid, "has_answer", ha, "答案在页", (anstxt[:8] in html) if anstxt else "空")
