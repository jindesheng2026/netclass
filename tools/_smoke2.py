import requests, sys
sys.stdout.reconfigure(encoding="utf-8")
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for u in ["/teacher","/practice","/library"]:
    r=s.get("http://127.0.0.1:8000"+u); print(u, r.status_code)
print("老师页题库题数行:", [l.strip() for l in s.get("http://127.0.0.1:8000/teacher").text.splitlines() if "题库题目" in l][:1])
