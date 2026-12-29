import requests, sys
sys.stdout.reconfigure(encoding="utf-8")
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
r=s.get("http://127.0.0.1:8000/teacher"); print("/teacher", r.status_code, "护栏版按钮文案在:", "护栏版" in r.text)
