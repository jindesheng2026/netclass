import requests
s = requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
for u in ("/", "/teacher", "/paper/735734", "/paper/735459"):
    print(u, s.get("http://127.0.0.1:8000"+u, timeout=30).status_code)
