import sys, re, requests
sys.path.insert(0, r"E:\jin\netclass"); sys.stdout.reconfigure(encoding="utf-8")
s = requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
t = s.get("http://127.0.0.1:8000/teacher/users").text
i = t.find('value="894"')
print(t[max(0,i-900):i+1400])
