import sys, time, requests
sys.stdout.reconfigure(encoding="utf-8")
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for i in range(3):
    t0=time.time(); r=s.get("http://127.0.0.1:8000/teacher"); print("第%d次 /teacher %d %.2fs" % (i+1, r.status_code, time.time()-t0))
