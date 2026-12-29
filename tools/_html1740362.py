import requests, re
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
h=s.get("http://127.0.0.1:8000/paper/735459", timeout=30).text
i=h.find("#1740362")
if i<0: i=h.find("1740362")
seg=h[i-200:i+1800]
print(seg)
