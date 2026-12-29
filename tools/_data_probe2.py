# -*- coding: utf-8 -*-
import sys, sqlite3, requests
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
def n(sql, *a): return c.execute(sql, a).fetchone()[0]
print("question_fp 无主题:", n("select count(*) from question_fp f left join questions q on q.id=f.qid where q.id is null"))
print("fp 覆盖题数:", n("select count(distinct qid) from question_fp"))
print("resources dup_of 指向不存在:", n("select count(*) from resources r where r.dup_of and not exists(select 1 from resources x where x.id=r.dup_of)"))
print("pool_block/manual_block:", n("select count(*) from pool_block"), n("select count(*) from manual_block"))
print("ingest_pending:", n("select count(*) from ingest_pending"))
print("parse_jobs:", n("select count(*) from parse_jobs"), "未完成:", n("select count(*) from parse_jobs where status!='done'"))
print("备份目录条数:", len(__import__('os').listdir(r"E:\jin\netclass\data\backup")))
B = "http://127.0.0.1:8000"
t = requests.Session(); t.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"})
for u in ["/q?kw=三角形", "/q?kw=", "/library?grade=八年级&subject=数学", "/library?page=2", "/topics?grade=八年级&subject=数学",
          "/teacher/gaps?page=3", "/teacher/review?page=1", "/plan/calendar", "/teacher/users?show=all"]:
    r = t.get(B + u)
    print(r.status_code, len(r.content), u)
