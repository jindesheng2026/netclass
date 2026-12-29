# -*- coding: utf-8 -*-
import sys, re, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = S.post("http://127.0.0.1:8000/practice/build",
           data={"grade":"初中","subject":"化学","ptype":"whole","layout":"exam",
                 "edition":"","term":"","unit":"1"}, allow_redirects=True)
t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
print("状态", r.status_code, "URL", r.url)
print("概要:", re.findall(r"(\d+) 题[^0-9]{0,6}满分 (\d+(?:\.\d+)?) 分", t)[:2])
print("差:", re.findall(r"差 \d+ 道", t)[:6])
print("细分提示:", re.findall(r"选择\s*\d+[^｜<]{0,90}", t)[:2])
# 看刚建的草稿里每题标签
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
d = c.execute("SELECT id,title,created_at FROM paper_drafts ORDER BY id DESC LIMIT 3").fetchall()
for x in d: print("草稿", x["id"], x["title"][:60], x["created_at"])
