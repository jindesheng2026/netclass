import sys, time, requests
sys.stdout.reconfigure(encoding="utf-8")
s=requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
t0=time.time(); r=s.get("http://127.0.0.1:8000/teacher"); print("/teacher", r.status_code, "%.1fs" % (time.time()-t0))
t0=time.time(); r=s.get("http://127.0.0.1:8000/teacher"); print("/teacher 二次(命中缓存)", "%.1fs" % (time.time()-t0))
t0=time.time(); d=s.get("http://127.0.0.1:8000/api/warmup/status").json(); print("status", "%.2fs" % (time.time()-t0), {k:d.get(k) for k in ('running','done','target')}, "含stats:", 'stats' in d)
