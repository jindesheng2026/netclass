# -*- coding: utf-8 -*-
"""D210 重解验收：卷详情页题数/答案数是否与库一致、资料库搜「答案」剩多少、组卷池可用。"""
import re, json, sqlite3, requests
B = "http://127.0.0.1:8000"
s = requests.Session()
r = s.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"}, timeout=20, allow_redirects=True)
print("login", r.status_code, flush=True)
c = sqlite3.connect(r"data/app.db")
out = []
for rid in (737454, 732920, 737130, 738611, 6192):
    q, a = c.execute("SELECT question_count,answer_count FROM resources WHERE id=?", (rid,)).fetchone()
    r = s.get(B + "/paper/%d" % rid, timeout=60)
    t = r.text
    m = re.search(r"共\s*(\d+)\s*题", t)
    m2 = re.search(r"带答案\s*(\d+)", t)
    out.append("卷 %-7s 库 %d 题/%d 答 | 页面 %s | 带答案 %s | 非试卷标记 %s | %s"
               % (rid, q, a, (m.group(1) if m else "?"), (m2.group(1) if m2 else "?"),
                  "非试卷" in t, r.status_code))
for path, kw in [("/library?kw=答案", "答案"), ("/library?kw=答题卡", "答题卡"),
                 ("/build", None), ("/search?kw=幂的运算", "幂")]:
    r = s.get(B + path, timeout=60)
    n = len(re.findall(kw, r.text)) if kw else 0
    m = re.search(r"共\s*(\d+)\s*[份个]", r.text)
    out.append("%-24s %s 命中'%s' %d 次 列表数 %s len %d" % (path, r.status_code, kw, n,
               (m.group(1) if m else "-"), len(r.text)))
open(r"data\_re_verify.txt", "w", encoding="utf-8").write("\n".join(out))
