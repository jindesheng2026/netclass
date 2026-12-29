# -*- coding: utf-8 -*-
import sys, requests, re
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r = S.get("http://127.0.0.1:8000/search?kw=摩擦力&subject=物理&sub=作图")
print("200?", r.status_code, "文案:", "0.1 秒" in r.text, "nav搜题:", r.text.count("搜题"))
r2 = S.get("http://127.0.0.1:8000/teacher")
print("teacher", r2.status_code, "搜题入口", r2.text.count("搜题"))
