# -*- coding: utf-8 -*-
import sys, re, requests
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = S.post("http://127.0.0.1:8000/practice/build",
           data={"grade":"初中","subject":"物理","ptype":"whole","layout":"exam",
                 "edition":"","term":"","unit":"1"}, allow_redirects=True)
t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
print("物理回归:", r.status_code, re.findall(r"(\d+) 题[^0-9]{0,6}满分 (\d+(?:\.\d+)?) 分", t)[:1], "差:", re.findall(r"差 \d+ 道", t)[:4])
