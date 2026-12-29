# -*- coding: utf-8 -*-
import sys, requests, re, os
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for qid in (15, 757918, 69979):
    r = S.get("http://127.0.0.1:8000/q/%d" % qid)
    srcs = re.findall(r'<img[^>]+src="([^"]+)"', r.text)
    codes = []
    for s in srcs[:4]:
        u = s if s.startswith("http") else "http://127.0.0.1:8000" + s
        codes.append(S.get(u).status_code)
    print(qid, r.status_code, "图数", len(srcs), codes)
print("--- media 缺失统计（emf/tiff 引用是否已有同名 png）")
import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
miss = tot = 0
for rid, imgs in c.execute("SELECT resource_id, images FROM questions WHERE images LIKE '%.emf%' OR images LIKE '%.tiff%' OR images LIKE '%.wmf%'"):
    try: arr = json.loads(imgs)
    except Exception: continue
    for fn in arr:
        if os.path.splitext(fn)[1].lower() in ('.emf','.tiff','.wmf'):
            tot += 1
            png = os.path.join(r"E:\jin\netclass\data\media", str(rid), os.path.splitext(fn)[0] + '.png')
            if not (os.path.exists(png) or os.path.exists(os.path.join(r"E:\jin\netclass\data\media", str(rid), fn))):
                miss += 1
print("emf/tiff/wmf 引用", tot, "缺文件", miss)
