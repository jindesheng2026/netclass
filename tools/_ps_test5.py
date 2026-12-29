# -*- coding: utf-8 -*-
import sys, re, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = s.post("http://127.0.0.1:8000/practice/build", data={"grade":"初中","subject":"数学","layout":"exam","ptype":"whole","term":"","edition":"","difficulty":"","title":"结构演示卷"}, allow_redirects=True)
did = int(re.search(r'/practice/draft/(\d+)', r.url).group(1))
p = s.get("http://127.0.0.1:8000/practice/draft/%d" % did)
line = [l.strip() for l in p.text.splitlines() if '满分' in l and '卷型' in l]
print(line[0][:160] if line else "NOT FOUND")
print("teacher", s.get("http://127.0.0.1:8000/teacher").status_code,
      "drill", s.get("http://127.0.0.1:8000/drill?grade=初中&subject=数学").status_code,
      "challenge", s.get("http://127.0.0.1:8000/challenge?grade=初中&subject=数学").status_code)
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.execute("delete from paper_drafts where id=?", (did,)); c.commit()
print("cleaned", did)
