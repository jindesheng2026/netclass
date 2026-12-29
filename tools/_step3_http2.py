# -*- coding: utf-8 -*-
import requests
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
for u in ("/paper/733674", "/q/1700439", "/q/756949"):
    x = s.get("http://127.0.0.1:8000"+u, timeout=30)
    print(u, x.status_code, len(x.text), "有答案" if ("答案" in x.text) else "无答案字样")
x = s.get("http://127.0.0.1:8000/q/1700439", timeout=30)
print("题1700439 含回填答案：", "小强家到他奶奶家的距离是240千米" in x.text)
