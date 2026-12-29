# -*- coding: utf-8 -*-
import sys, re, requests
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for sub, kw in (("工艺流程","制备"), ("综合计算","质量分数"), ("科普阅读","材料"), ("实验探究","探究")):
    r = S.get("http://127.0.0.1:8000/search", params={"kw":kw,"subject":"化学","sub":sub})
    t = re.sub(r"<[^>]+>", " ", r.text); t = re.sub(r"\s+", " ", t)
    m = re.search(r"命中 ([\d,]+) 道[^ ]* · 第 (\d+)/(\d+) 页 · ([\d.]+) 秒", t)
    print(sub, kw, "->", m.groups() if m else "无命中")
