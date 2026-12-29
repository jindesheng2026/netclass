import re, requests
B = "http://127.0.0.1:8000"
s = requests.Session()
s.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"}, timeout=20, allow_redirects=True)
out = []
for q in ("答案", "参考答案", "答案.pdf"):
    r = s.get(B + "/library", params={"q": q}, timeout=60)
    names = re.findall(r'href="/paper/(\d+)"[^>]*>\s*([^<]{2,80})', r.text)
    out.append("== q=%s 卡 %d" % (q, len(names)))
    for rid, nm in names:
        out.append("   %-7s %s" % (rid, nm.strip()[:60]))
open(r"data\_re_libnames.txt", "w", encoding="utf-8").write("\n".join(out))
