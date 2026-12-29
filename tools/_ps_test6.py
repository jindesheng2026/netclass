# -*- coding: utf-8 -*-
import sys, re, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = s.post("http://127.0.0.1:8000/practice/build", data={"grade":"初中","subject":"数学","layout":"exam","ptype":"whole","term":"","edition":"","difficulty":"","title":"结构演示卷"}, allow_redirects=True)
did = int(re.search(r'/practice/draft/(\d+)', r.url).group(1))
t = s.get("http://127.0.0.1:8000/practice/draft/%d" % did).text
for frag in ["满分 100 分", "满分 100.0 分", "卷型：深圳中考·数学（目标 100 分、90 分钟）", "差 "]:
    print(frag, "→", frag in t)
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.execute("delete from paper_drafts where id=?", (did,)); c.commit()
print("cleaned", did)
