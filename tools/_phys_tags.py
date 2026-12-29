# -*- coding: utf-8 -*-
import sys, re, requests
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
p = S.get("http://127.0.0.1:8000/practice/draft/680")
t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p.text))
print(re.findall(r"第 (\d+) 题\s*([^\s]+)\s*(\d+(?:\.\d+)?) 分\s*#(\d+)", t))
