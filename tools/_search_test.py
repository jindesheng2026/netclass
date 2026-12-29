# -*- coding: utf-8 -*-
import sys, re, requests
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for qs in ("?kw=摩擦力", "?kw=摩擦力&subject=物理", "?kw=欧姆定律&kind=choice", "?kw=摩", "?kw=欧姆定律&page=3"):
    r = S.get("http://127.0.0.1:8000/search" + qs)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
    m = re.findall(r"命中 ([\d,]+) 道[^ ]* · 第 (\d+)/(\d+) 页 · ([\d.]+) 秒", t)
    print(qs, r.status_code, m[:1], "mark数:", r.text.count("<mark>"))
print("学员访问:", end=" ")
S2 = requests.Session()
S2.post("http://127.0.0.1:8000/login", data={"username":"huanghaoran","password":"123456"})
print(S2.get("http://127.0.0.1:8000/search?kw=摩擦力", allow_redirects=False).status_code)
