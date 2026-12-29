# -*- coding: utf-8 -*-
import sys, re, json, requests
sys.stdout.reconfigure(encoding="utf-8")
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"})
# 化学：新建→确认→看考试页分值
r = s.post("http://127.0.0.1:8000/practice/build", data={"grade":"初中","subject":"化学","layout":"exam","ptype":"whole","term":"","edition":"","difficulty":"","title":"测试化学卷"}, allow_redirects=True)
did = int(re.search(r'/practice/draft/(\d+)', r.url).group(1))
print("did", did)
r = s.post("http://127.0.0.1:8000/practice/draft/%d/confirm" % did, allow_redirects=True)
eid = int(re.search(r'/exam/(\d+)', r.url).group(1))
print("eid", eid, "满分", re.search(r'满分 ([\d.]+)', r.text).group(1))
print("各题分值", re.findall(r'｜ ([\d.]+) 分', r.text))
# 交卷（空答）
r2 = s.post("http://127.0.0.1:8000/exam/%d/submit" % eid, json={"answers": {}})
print("submit", r2.status_code)
r3 = s.get("http://127.0.0.1:8000/result/%d" % eid)
print("result", r3.status_code, re.findall(r'满分[^<]*', r3.text)[:2])
print("EXAM_IDS", json.dumps([651, eid]), "DRAFT_IDS", json.dumps([did]))
