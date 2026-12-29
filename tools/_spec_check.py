# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"E:\jin\netclass")
sys.stdout.reconfigure(encoding="utf-8")
import re, requests
from paper_specs import for_paper
for s in ("数学","化学","物理"):
    p = for_paper("初中", s)
    print(s, p["name"], "题数", p["n"], "满分", p["total"], "分钟", p["minutes"])
    for sec in p["sections"]:
        print("   ", sec["kind"], sec["n"], sec["scores"], sec["sum"])
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for path in ("/practice/build", "/practice"):
    for s in ("数学","化学","物理"):
        r = S.get("http://127.0.0.1:8000" + path, params={"grade":"初中","subject":s})
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
        m = re.findall(r"深圳中考[^。，]{0,60}", t)
        print(path, s, r.status_code, m[:3])
