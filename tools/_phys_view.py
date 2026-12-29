# -*- coding: utf-8 -*-
import sys, re, requests
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = S.get("http://127.0.0.1:8000/practice/build", params={"grade":"初中","subject":"物理"})
did = re.findall(r"/practice/draft/(\d+)", r.text)
print("草稿:", did[:3])
p = S.get("http://127.0.0.1:8000/practice/draft/%s" % did[0])
t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p.text))
i = t.find("第 1 题")
print(t[i-40:i+1400])
