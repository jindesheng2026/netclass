# -*- coding: utf-8 -*-
import sys, json, re, requests
sys.stdout.reconfigure(encoding="utf-8")
s = requests.Session()
r = s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, allow_redirects=True)
print("login", r.status_code, len(r.text))
g = s.get("http://127.0.0.1:8000/practice/build?grade=初中&subject=数学")
print("GET build", g.status_code)
for m in re.findall(r'<option value="(exam|free)"[^>]*>([^<]*)</option>', g.text):
    print("  opt", m)
print("  quota inputs:", re.findall(r'name="(choice|fill|calc|solve)"[^>]*value="(\d+)"', g.text))
EOF_MARK = None
for subj, url in [("数学","/practice/draft/"),]:
    pass
def build(grade, subject, extra=None):
    data = {"grade":grade,"subject":subject,"layout":"exam","ptype":"whole","term":"","edition":"","difficulty":"","title":""}
    if extra: data.update(extra)
    r = s.post("http://127.0.0.1:8000/practice/build", data=data, allow_redirects=True)
    m = re.search(r'/practice/draft/(\d+)', r.url)
    did = int(m.group(1)) if m else None
    print("POST build", grade, subject, r.status_code, "did=", did)
    if did:
        p = s.get("http://127.0.0.1:8000/practice/draft/%d" % did)
        head = re.search(r'满分 ([\d.]+) 分', p.text)
        spec = re.search(r'卷型：([^（]+)（([^）]*)）', p.text)
        nq = re.findall(r'第 (\d+) 题', p.text)
        scores = re.findall(r'</span>\s*<span>([\d.]+) 分</span>', p.text)
        print("   preview", p.status_code, "总题", len(set(nq)), "满分", head.group(1) if head else "?", "卷型", spec.group(0) if spec else "-")
        print("   前12个分值", scores[:12])
    return did
build("初中","数学")
build("初中","化学")
build("初中","物理")
