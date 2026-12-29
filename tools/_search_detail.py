# -*- coding: utf-8 -*-
import sys, requests, re
sys.stdout.reconfigure(encoding="utf-8")
S = requests.Session()
S.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
for qid in (1988368, 1835993, 1835924):
    r = S.get("http://127.0.0.1:8000/q/%d" % qid)
    t = re.sub(r"<[^>]+>", " ", r.text)
    t = re.sub(r"\s+", " ", t)
    print(qid, r.status_code, len(r.text), t[t.find("第"):][:90])
