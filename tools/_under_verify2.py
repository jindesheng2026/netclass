# -*- coding: utf-8 -*-
"""D210 重解验收 v2：正确参数（q= 关键词），组卷页 /practice/build，搜题 /search"""
import re, sqlite3, requests
B = "http://127.0.0.1:8000"
s = requests.Session()
s.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"}, timeout=20, allow_redirects=True)
c = sqlite3.connect(r"data/app.db")
out = []
for rid in (737454, 732920, 737130, 738611, 6192, 24761):
    q, a, st = c.execute("SELECT question_count,answer_count,parse_status FROM resources WHERE id=?", (rid,)).fetchone()
    r = s.get(B + "/paper/%d" % rid, timeout=90)
    t = r.text
    m = re.search(r"共\s*(\d+)\s*题", t)
    out.append("卷 %-7s %-9s 库 %d/%d | 页面共 %s 题 | 非试卷页 %s | HTTP %s"
               % (rid, st, q, a, (m.group(1) if m else "?"), "不需要解析" in t or "非试卷" in t, r.status_code))
for path in ("/library?q=答案", "/library?q=答题卡", "/library?q=幂的运算", "/practice/build", "/search?kw=幂的运算"):
    r = s.get(B + path, timeout=90)
    t = r.text
    n_items = len(re.findall(r"<a[^>]+href=\"/paper/\d+\"", t))
    out.append("%-22s HTTP %s 卷卡 %d len %d" % (path, r.status_code, n_items, len(t)))
open(r"data\_re_verify2.txt", "w", encoding="utf-8").write("\n".join(out))
