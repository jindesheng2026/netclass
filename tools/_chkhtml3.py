import requests, re
s = requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
for qid in (1740362, 1754879, 1754320):
    h = s.get("http://127.0.0.1:8000/q/%d" % qid, timeout=30).text
    imgs = [m.group(0) for m in re.finditer(r'<img[^>]*q-img[^>]*>', h)]
    print("#%d" % qid, len(imgs))
    for x in imgs[:3]: print("   ", x)
