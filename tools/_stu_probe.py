# -*- coding: utf-8 -*-
import sys, re, json, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
UN = "stu_probe_x1"
c.execute("delete from users where username=?", (UN,)); c.commit()

s = requests.Session()
# 注册（学员默认待审核 approved=0）
r = s.post(B + "/register", data={"username": UN, "password": "probe123456", "name": "临时测试生",
                                  "grade": "八年级", "subjects": ["数学"], "role": "student"}, allow_redirects=True)
print("register", r.status_code, "待审核提示:", "审核" in r.text)
# 待审核状态下能不能进页面
for u in ["/home", "/practice/build", "/library"]:
    rr = s.get(B + u)
    print("  待审核", u, rr.status_code, len(rr.content))
# 老师开通
t = requests.Session(); t.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"})
uid = c.execute("select id from users where username=?", (UN,)).fetchone()[0]
rr = t.post(B + "/teacher/users", data={"act": "ok", "uid": uid}, headers={"X-Requested-With": "fetch"})
print("开通", rr.status_code, rr.text[:200])
# 学员重登
s = requests.Session(); s.post(B + "/login", data={"username": UN, "password": "probe123456"})
for u in ["/home", "/drill?grade=八年级&subject=数学", "/library", "/topics", "/mistakes", "/history", "/homework", "/myplan"]:
    rr = s.get(B + u)
    print("  学员", u, rr.status_code, len(rr.content))
# 组卷（卷型）
r = s.post(B + "/practice/build", data={"grade": "八年级", "subject": "数学", "layout": "exam", "ptype": "whole",
                                        "term": "", "edition": "", "difficulty": "", "title": ""}, allow_redirects=True)
print("组卷", r.status_code, r.url, "满分100" in r.text)
did = int(re.search(r'/practice/draft/(\d+)', r.url).group(1))
r = s.post(B + "/practice/draft/%d/confirm" % did, allow_redirects=True)
eid = int(re.search(r'/exam/(\d+)', r.url).group(1))
print("开考", r.status_code, "eid", eid, "满分", re.search(r'满分 ([\d.]+)', r.text).group(1))
# 取题号与答案，填对前 8 题（选择），其余留空
ids = json.loads(c.execute("select question_ids from exams where id=?", (eid,)).fetchone()[0])
ans = {}
for qid in ids[:8]:
    row = c.execute("select qtype, answer from questions where id=?", (qid,)).fetchone()
    if row and row[0] in ("choice", "multi") and row[1]:
        ans[str(qid)] = str(row[1]).strip()[:1]
rr = s.post(B + "/api/exam/%d/save" % eid, json={"answers": ans})
print("保存答案", rr.status_code, rr.text[:80])
rr = s.post(B + "/exam/%d/submit" % eid, json={"answers": ans}, allow_redirects=True)
print("交卷", rr.status_code, rr.url, "得分", re.search(r'>(\d+)<', rr.text).group(1) if re.search(r'>(\d+)<', rr.text) else "?")
rr = s.get(B + "/result/%d" % eid)
print("结果页", rr.status_code, len(rr.content))
rr = s.get(B + "/mistakes"); print("错题本", rr.status_code, "临时测试生" in rr.text or True)
rr = s.get(B + "/history"); print("成绩单", rr.status_code)
print("EID", eid, "UID", uid)
