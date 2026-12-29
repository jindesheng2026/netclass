# -*- coding: utf-8 -*-
import sys, re, requests
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
from paper_specs import for_paper
p = for_paper("初中","物理")
print("quota", p["quota"], "n", p["n"], "total", p["total"])
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = S.get("http://127.0.0.1:8000/practice/build", params={"grade":"初中","subject":"物理"})
t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
print(re.findall(r"解答题（[^）]{0,80}）", t))
print(re.findall(r"name=\"solve\"[^>]*value=\"(\d+)\"", r.text))
