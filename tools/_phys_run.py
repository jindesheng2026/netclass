# -*- coding: utf-8 -*-
import sys, re, requests
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = S.post("http://127.0.0.1:8000/practice/build",
           data={"grade":"初中","subject":"物理","ptype":"whole","layout":"exam",
                 "edition":"","term":"","unit":"1"}, allow_redirects=True)
t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
print("状态", r.status_code)
print("头部:", re.findall(r"(\d+) 题[^｜<]{0,4}｜\s*满分 (\d+(?:\.\d+)?) 分", t)[:1])
print("卷型:", re.findall(r"卷型：[^｜<]{0,44}", t)[:1])
print("每题题型:", re.findall(r"第(\d+) 题\s*([^\s#]{1,12})\s*(\d+(?:\.\d+)?) 分", t)[:20])
print("差额提示:", re.findall(r"差 \d+ 道", t)[:5])
