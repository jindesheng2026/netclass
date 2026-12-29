# -*- coding: utf-8 -*-
import sys, sqlite3, requests, collections
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, r"E:\jin\netclass")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
c.row_factory = sqlite3.Row
def one(sql, *a):
    r = c.execute(sql, a).fetchone()
    return dict(r) if r else None

rid_math = one("select id from resources where subject='数学' and parse_status='parsed' and question_count>10 order by id desc limit 1")['id']
rid_phys = one("select id from resources where subject='物理' and parse_status='parsed' and question_count>10 order by id desc limit 1")['id']
qid = one("select id from questions where has_answer=1 order by id desc limit 1")['id']
eid_done = one("select id from exams where status='done' order by id desc limit 1")
eid_on = one("select id from exams where status='ongoing' order by id desc limit 1")
pid = one("select id from plans order by id desc limit 1")
hid = one("select id from homework order by id desc limit 1")
print("samples", rid_math, rid_phys, qid, dict(eid_done or {}), dict(eid_on or {}), dict(pid or {}), dict(hid or {}))

B = "http://127.0.0.1:8000"
s = requests.Session()
s.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"})
gets = [
 "/", "/home", "/account", "/aids", "/aids.csv", "/library", "/calc", "/challenge", "/drill",
 "/history", "/homework", "/mistakes", "/myplan", "/plans", "/topics", "/practice/build",
 "/make", "/make/plan", "/teacher", "/teacher/codes", "/teacher/codes.csv", "/teacher/cond",
 "/teacher/cond.csv", "/teacher/cond_by_file.csv", "/teacher/gaps", "/teacher/gaps.csv",
 "/teacher/review", "/teacher/users", "/api/topics", "/api/warmup/status",
 "/paper/%d" % rid_math, "/paper/%d/answers" % rid_math, "/q/%d" % qid,
 "/question/%d/edit" % qid, "/teacher/review/%d" % rid_math,
 "/download/%d" % rid_math,
]
if eid_done: gets += ["/result/%d" % eid_done['id']]
if eid_on: gets += ["/exam/%d" % eid_on['id']]
if pid: gets += ["/plan/%d" % pid['id']]
bad = []
for u in gets:
    try:
        r = s.get(B + u, timeout=60, allow_redirects=True)
        flag = "OK " if r.status_code == 200 else ("REDIR" if r.status_code in (301,302) else "BAD")
        if r.status_code >= 400: bad.append((u, r.status_code, r.text[:200].replace("\n"," ")))
        print(flag, r.status_code, len(r.content), u)
    except Exception as e:
        bad.append((u, "EXC", str(e)[:200])); print("EXC", u, e)
print("\n=== 异常 ===")
for b in bad: print(b)
