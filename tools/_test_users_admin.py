# -*- coding: utf-8 -*-
"""验证账号审核页的停用/恢复/删除"""
import requests, sqlite3, sys, re
from werkzeug.security import generate_password_hash
sys.stdout.reconfigure(encoding="utf-8")
B = "http://127.0.0.1:8000"
DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB, timeout=30); c.row_factory = sqlite3.Row
UN = "zz_probe_stu"
c.execute("DELETE FROM users WHERE username=?", (UN,))
c.execute("INSERT INTO users(username,password_hash,name,role,grade,subjects,created_at,approved,disabled) VALUES(?,?,?,?,?,?,?,0,0)",
          (UN, generate_password_hash("probe12345"), "探针学员", "student", "八年级", "数学", "2026-12-06 17:0:00"))
c.commit(); uid = c.execute("select id from users where username=?", (UN,)).fetchone()["id"]
print("测试账号 id", uid)
s = requests.Session()
r = s.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"}, allow_redirects=False, timeout=20)
print("老师登录", r.status_code)
r = s.get(B + "/teacher/users", timeout=20)
html = r.text
print("页面 200:", r.status_code, "| 有「停用」按钮:", ">停用<" in html, "| 有「删除」按钮:", ">删除<" in html)
print("开通:", s.post(B + "/teacher/users", data={"uid": uid, "act": "ok"}, allow_redirects=False, timeout=20).status_code,
      c.execute("select approved from users where id=?", (uid,)).fetchone()[0])
print("停用:", s.post(B + "/teacher/users", data={"uid": uid, "act": "disable"}, allow_redirects=False, timeout=20).status_code,
      dict(c.execute("select disabled,disabled_at from users where id=?", (uid,)).fetchone()))
# 学员登录应被拒
s2 = requests.Session()
r2 = s2.post(B + "/login", data={"username": UN, "password": "probe12345"}, allow_redirects=False, timeout=20)
print("停用后登录被拒(200+提示):", r2.status_code, "已停用" in r2.text)
print("恢复:", s.post(B + "/teacher/users", data={"uid": uid, "act": "enable"}, allow_redirects=False, timeout=20).status_code,
      dict(c.execute("select disabled,disabled_at from users where id=?", (uid,)).fetchone()))
r3 = s2.post(B + "/login", data={"username": UN, "password": "probe12345"}, allow_redirects=False, timeout=20)
print("恢复后能登录 302:", r3.status_code)
# 未带 confirm 的删除应被挡
r4 = s.post(B + "/teacher/users", data={"uid": uid, "act": "del"}, allow_redirects=False, timeout=20)
print("无确认删除被挡（账号还在）:", c.execute("select count(*) from users where id=?", (uid,)).fetchone()[0])
# 正式删除
r5 = s.post(B + "/teacher/users", data={"uid": uid, "act": "del", "confirm": "yes"}, allow_redirects=False, timeout=20)
print("确认后删除 302:", r5.status_code, "| 库里还剩:",
      c.execute("select count(*) from users where id=?", (uid,)).fetchone()[0])
# 老师账号不可删
tid = c.execute("select id from users where role='teacher' limit 1").fetchone()[0]
s.post(B + "/teacher/users", data={"uid": tid, "act": "del", "confirm": "yes"}, allow_redirects=False, timeout=20)
print("老师账号仍在:", c.execute("select count(*) from users where id=?", (tid,)).fetchone()[0])
