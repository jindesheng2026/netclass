import requests
s = requests.Session()
print("login", s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20).status_code)
for u in ("/", "/teacher", "/teacher/cond", "/teacher/review", "/paper/733674"):
    x = s.get("http://127.0.0.1:8000"+u, timeout=30)
    print(u, x.status_code, len(x.text))
t = s.get("http://127.0.0.1:8000/teacher", timeout=30).text
print("题数 1,094,603:", "1,094,603" in t, "｜ 缺条件 0:", "缺条件" in t)
