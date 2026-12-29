import requests, re
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
h=s.get("http://127.0.0.1:8000/q/1740362", timeout=30).text
for m in re.finditer("26x", h):
    print("----", m.start())
    print(h[m.start()-500:m.start()+200].replace("\n"," "))
