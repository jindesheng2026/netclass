# -*- coding: utf-8 -*-
import sys, re, requests, json
sys.stdout.reconfigure(encoding="utf-8")
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
# 数学卷预览：核对解答题 7 题分值
p = s.get("http://127.0.0.1:8000/practice/draft/663")
sc = re.findall(r'<span>([\d.]+) 分</span>', p.text)
print("数学 20 题分值:", sc)
print("合计:", sum(float(x) for x in sc))
# 化学预览 1.5 分是否正常显示
c = s.get("http://127.0.0.1:8000/practice/draft/664")
print("化学前12:", re.findall(r'<span>([\d.]+) 分</span>', c.text)[:12])
# 确认开考（数学）
r = s.post("http://127.0.0.1:8000/practice/draft/663/confirm", allow_redirects=True)
print("confirm", r.status_code, r.url)
m = re.search(r'满分 ([\d.]+)', r.text)
print("考试页满分:", m.group(1) if m else "?")
print("考试页各题分值:", re.findall(r'｜ ([\d.]+) 分', r.text))
