# -*- coding: utf-8 -*-
import sys, requests, re
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for qs in ("?kw=摩擦力&subject=物理&grade=八年级", "?kw=摩擦力&subject=物理&grade=九年级&sub=实验", "?kw=x%25", "?kw=100%25"):
    r = S.get("http://127.0.0.1:8000/search" + qs)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
    m = re.findall(r"命中 ([\d,]+) 道", t)
    print(qs, r.status_code, m[:1], "五秒错误" if "Traceback" in r.text else "")
