# -*- coding: utf-8 -*-
import sys, re, requests
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = S.get("http://127.0.0.1:8000/practice/build", params={"grade":"初中","subject":"数学"})
did = re.findall(r"/practice/draft/(\d+)", r.text)
print("草稿:", did[:6])
for d in did[:4]:
    p = S.get("http://127.0.0.1:8000/practice/draft/%s" % d)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p.text))
    head = re.findall(r"(\d+) 题[^｜]{0,4}｜\s*满分 (\d+(?:\.\d+)?) 分", t)
    sc = re.findall(r"(\d+(?:\.\d+)?) 分", t)[:26]
    print(d, head[:1], sc)
