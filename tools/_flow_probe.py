# -*- coding: utf-8 -*-
import sys, re, json, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
uid = c.execute("select id from users where username='stu_probe_x1'").fetchone()[0]
t = requests.Session(); t.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"})
s = requests.Session(); s.post(B + "/login", data={"username": "stu_probe_x1", "password": "probe123456"})

# --- 培训计划 ---
r = t.post(B + "/plan/new", data={"student_id": uid, "grade": "八年级", "total_lessons": "20", "price": "200"}, allow_redirects=True)
pid = c.execute("select id from plans where student_id=? order by id desc", (uid,)).fetchone()
pid = pid[0] if pid else None
print("建计划", r.status_code, "pid", pid)
if pid:
    r = t.post(B + "/plan/%d" % pid, data={"action": "lesson", "date": "2026-12-06", "hours": "2", "note": "测试一课", "pay_now": "1", "pay_amount": "400"}, allow_redirects=True)
    print("  登记课时+收款", r.status_code, "应收" in r.text or "已登记" in r.text)
    r = t.post(B + "/plan/calendar/add", data={"plan_id": pid, "weekday": "6", "start_time": "16:00", "hours": "2"}, allow_redirects=True)
    print("  排课", r.status_code)
    r = s.get(B + "/myplan"); print("  学员我的课程", r.status_code, "测试一课" in r.text)
    print("  计划汇总", c.execute("select total_lessons, price, status from plans where id=?", (pid,)).fetchone(),
          c.execute("select kind, hours, amount from plan_records where plan_id=?", (pid,)).fetchall())

# --- 作业 ---
r = t.post(B + "/homework/new", data={"student_id": uid, "grade": "八年级", "subject": "数学", "topic": "", "qcount": "5", "difficulty": "", "due_date": "2026-12-10", "note": "测试作业"}, allow_redirects=True)
hid = c.execute("select id from homework where student_id=? order by id desc", (uid,)).fetchone()
hid = hid[0] if hid else None
print("布置作业", r.status_code, "hid", hid)
r = s.get(B + "/homework"); print("  学员看到作业", r.status_code, "测试作业" in r.text)
if hid:
    r = s.post(B + "/homework/%d/start" % hid, allow_redirects=True)
    m = re.search(r'/exam/(\d+)', r.url)
    eid = int(m.group(1)) if m else None
    print("  开始做", r.status_code, "eid", eid)
    if eid:
        ids = json.loads(c.execute("select question_ids from exams where id=?", (eid,)).fetchone()[0])
        ans = {}
        for qid in ids:
            row = c.execute("select qtype, answer from questions where id=?", (qid,)).fetchone()
            if row and row[0] in ("choice", "multi") and row[1]:
                ans[str(qid)] = str(row[1]).strip()[:1]
        rr = s.post(B + "/exam/%d/submit" % eid, json={"answers": ans}, allow_redirects=True)
        print("  交卷", rr.status_code, c.execute("select status, score, exam_id from homework where id=?", (hid,)).fetchone())
        print("  结果页", s.get(B + "/result/%d" % eid).status_code)

# --- 复核（老师改分） ---
if hid and eid:
    rr = t.post(B + "/result/%d/review" % eid, data={"score_%d" % ids[0]: "1"}, allow_redirects=True)
    print("复核", rr.status_code, c.execute("select score, up_over from exams where id=?", (eid,)).fetchone())

# --- 导出权限复测 ---
c.execute("update users set approved=0 where id=?", (uid,)); c.commit()
s2 = requests.Session(); s2.post(B + "/login", data={"username": "stu_probe_x1", "password": "probe123456"})
for u, d in [("/export/paper/738828", {}), ("/export/drill", {"grade": "八年级", "subject": "数学", "count": "3"}),
             ("/export/challenge", {"grade": "八年级", "subject": "数学", "count": "3"})]:
    rr = s2.post(B + u, data=d, allow_redirects=True)
    print("未开通导出", u, rr.status_code, "开通" in rr.text, len(rr.content))
c.execute("update users set approved=1 where id=?", (uid,)); c.commit()
rr = s2.post(B + "/export/exam/%d" % eid, data={}, allow_redirects=True)
print("开通后导出自己卷", rr.status_code, rr.headers.get("Content-Type", "")[:60], len(rr.content))
rr = s2.post(B + "/export/paper/738828", data={}, allow_redirects=True)
print("开通后导出资料", rr.status_code, rr.headers.get("Content-Type", "")[:60], len(rr.content))
print("PID", pid, "HID", hid, "EID", eid, "UID", uid)
