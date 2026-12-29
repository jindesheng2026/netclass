import sys, re, requests
sys.stdout.reconfigure(encoding="utf-8")
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r=s.get("http://127.0.0.1:8000/teacher/gaps"); print("/teacher/gaps", r.status_code)
m=re.search(r"待补 ([\d,]+) 道", r.text); print("工作台待补:", m.group(1) if m else "未找到")
