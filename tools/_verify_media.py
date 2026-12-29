# -*- coding: utf-8 -*-
import requests
s = requests.Session()
r = s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
print("登录", r.status_code)
tests = [
    ("跨目录回退 /media/17227/p17226_002.png", "/media/17227/p17226_002.png"),
    ("跨目录回退 /media/17227/p17226_199.png", "/media/17227/p17226_199.png"),
    ("本目录正常 /media/17227/g17227_p10_16.png", "/media/17227/g17227_p10_16.png"),
    ("不存在 /media/17227/p99999_001.png", "/media/17227/p99999_001.png"),
    ("穿越 /media/17227/../17226/p17226_002.png", "/media/17227/..%2F17226%2Fp17226_002.png"),
]
for name, u in tests:
    try:
        rr = s.get("http://127.0.0.1:8000" + u, timeout=20)
        print("%-46s %s %s %s" % (name, rr.status_code, rr.headers.get("Content-Type","")[:20], len(rr.content)))
    except Exception as e:
        print(name, "ERR", e)
