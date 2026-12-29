# -*- coding: utf-8 -*-
import sys, re, json, requests, sqlite3, time
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
t = requests.Session(); t.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"})

# 1) 造一张卷并手动把开始时间改到 2 小时前，看超时后能否交卷
r = t.post(B + "/practice/build", data={"grade": "初中", "subject": "数学", "layout": "exam", "ptype": "whole",
                                        "term": "", "edition": "", "difficulty": "", "title": "超时测试卷"}, allow_redirects=True)
did = int(re.search(r'/practice/draft/(\d+)', r.url).group(1))
r = t.post(B + "/practice/draft/%d/confirm" % did, allow_redirects=True)
eid = int(re.search(r'/exam/(\d+)', r.url).group(1))
c.execute("update exams set created_at=datetime('now','-2 hour','localtime') where id=?", (eid,)); c.commit()
r = t.get(B + "/exam/%d" % eid)
left = re.search(r'(\d+):(\d+)', r.text)
print("超时页", r.status_code, "倒计时片段", left.group(0) if left else None, "有交卷按钮", "交卷" in r.text)
r = t.post(B + "/exam/%d/submit" % eid, json={"answers": {}}, allow_redirects=True)
print("超时交卷", r.status_code, r.url, c.execute("select status, score, total_score from exams where id=?", (eid,)).fetchone())
# 清理
c.execute("delete from answers where exam_id=?", (eid,)); c.execute("delete from exams where id=?", (eid,)); c.commit()

# 2) 备份
r = t.post(B + "/backup/now", allow_redirects=True)
print("备份", r.status_code, "已备份" in r.text, re.search(r'data[\\/]backup[^<\s]*', r.text).group(0) if re.search(r'data[\\/]backup[^<\s]*', r.text) else "")

# 3) 统计卡与库核对
import sqlite3 as s3
n_noans = c.execute("select count(*) from questions where has_answer=0").fetchone()[0]
n_all = c.execute("select count(*) from questions").fetchone()[0]
t0 = time.time(); r = t.get(B + "/teacher"); dt = time.time() - t0
body = r.text
print("teacher", r.status_code, "%.2fs" % dt, "没有答案的题", f"{n_noans:,}" in body, "题库总量", f"{n_all:,}" in body)
t0 = time.time(); r2 = t.get(B + "/teacher"); print("teacher 二次", "%.2fs" % (time.time() - t0))
