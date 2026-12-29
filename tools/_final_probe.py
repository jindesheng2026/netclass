# -*- coding: utf-8 -*-
import sys, re, requests, sqlite3
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
t = requests.Session(); t.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"})
print("模板改动页:", [(u, t.get(B + u).status_code) for u in ["/drill?grade=八年级&subject=数学", "/challenge?grade=八年级&subject=数学", "/calc", "/history"]])
# 计算训练分组开考
r = t.post(B + "/exam/start/paper/738828", data={"group": "1"}, allow_redirects=True)
m = re.search(r'/exam/(\d+)', r.url)
print("计算训练开考", r.status_code, "eid", m.group(1) if m else None)
peid = int(m.group(1)) if m else None
# 卡密与成卷页面
print("redeem", t.get(B + "/redeem").status_code, "make", t.get(B + "/make").status_code)
pid = c.execute("select id from make_papers order by id desc limit 1").fetchone()
if pid: print("make paper", t.get(B + "/make/paper/%d" % pid[0]).status_code)
bid = c.execute("select id from make_batches order by id desc limit 1").fetchone()
if bid: print("make batch", t.get(B + "/make/batch/%d" % bid[0]).status_code)
# 清理测试数据
uid = c.execute("select id from users where username='stu_probe_x1'").fetchone()
if uid:
    uid = uid[0]
    eids = [r[0] for r in c.execute("select id from exams where user_id=?", (uid,))]
    if peid: eids.append(peid)
    for e in eids:
        c.execute("delete from answers where exam_id=?", (e,))
        c.execute("delete from exams where id=?", (e,))
    c.execute("delete from homework where student_id=?", (uid,))
    c.execute("delete from schedule where student_id=?", (uid,)) if c.execute("select name from sqlite_master where name='schedule'").fetchone() else None
    c.execute("delete from schedules where student_id=?", (uid,))
    c.execute("delete from plan_records where student_id=?", (uid,))
    c.execute("delete from plans where student_id=?", (uid,))
    c.execute("delete from paper_drafts where user_id=?", (uid,))
    c.execute("delete from login_events where user_id=?", (uid,))
    c.execute("delete from users where id=?", (uid,))
c.execute("delete from paper_drafts where id=670")
c.commit()
print("清理完成: 用户", c.execute("select count(*) from users where username='stu_probe_x1'").fetchone()[0],
      "测试考试", c.execute("select count(*) from exams where id in (653,654)").fetchone()[0],
      "计划", c.execute("select count(*) from plans").fetchone()[0],
      "作业", c.execute("select count(*) from homework").fetchone()[0],
      "草稿", c.execute("select count(*) from paper_drafts").fetchone()[0])
