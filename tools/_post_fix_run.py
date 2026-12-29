# -*- coding: utf-8 -*-
import sys, re, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
made = []
for subj in ("数学","物理","化学"):
    r = S.post("http://127.0.0.1:8000/practice/build",
               data={"grade":"九年级","subject":subj,"ptype":"whole","layout":"exam",
                     "edition":"","term":"","unit":"1"}, allow_redirects=True)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
    print(subj, r.status_code, re.findall(r"(\d+) 题[^0-9]{0,6}满分 (\d+(?:\.\d+)?) 分", t)[:1], "差:", re.findall(r"差 \d+ 道", t)[:3])
    if r.status_code == 200 and "/practice/draft/" in r.url:
        made.append(int(r.url.rstrip("/").split("/")[-1]))
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.execute("DELETE FROM paper_drafts WHERE id IN (%s)" % ",".join(map(str, made))); c.commit()
print("清掉测试草稿", made, "剩余", c.execute("SELECT COUNT(*) FROM paper_drafts").fetchone()[0])
