# -*- coding: utf-8 -*-
import sys, json, sqlite3
sys.path.insert(0, r"E:\jin\netclass")
import requests, ingest
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
nq = con.execute("select count(*) from questions where resource_id=738869").fetchone()[0]
nfp = con.execute("select count(*) from question_fp where qid in (select id from questions where resource_id=738869)").fetchone()[0]
res = con.execute("select parse_status,question_count,answer_count,parse_msg from resources where id=738869").fetchone()
pick = con.execute("select count(*) from questions where resource_id=738869 and pickable=1").fetchone()[0]
print("确认结果: 题=%d 指纹=%d 可组卷=%d" % (nq, nfp, pick))
print("资源:", dict(res))

# --- reject 路径：再复制一份 738848 -> 738870
src = con.execute("select * from resources where id=738848").fetchone()
newid = con.execute("select max(id)+1 from resources").fetchone()[0]
cols = [k for k in src.keys() if k not in ('id',)]
vals = [src[k] for k in cols]
sql = "insert into resources(id,%s) values(?,%s)" % (','.join(cols), ','.join('?'*len(cols)))
con.execute(sql, [newid] + vals)
con.commit()
qs = [dict(x) for x in con.execute("select seq,qtype,stem,options,answer,analysis,points,score,images,has_answer from questions where resource_id=738848 order by seq")]
for q in qs:
    for k in ('options','points','images'):
        q[k] = json.loads(q[k] or '[]')
con.close()
print("reject 测试新卷 =", newid, "->", ingest.save_questions(newid, qs, 'parsed', '测试用', 90, '中'))

s = requests.Session(); s.post("http://127.0.0.1:8000/login", data={"username":"web_t","password":"zhycsz59"}, timeout=20)
r = s.post("http://127.0.0.1:8000/teacher/review/%d/reject" % newid, timeout=60, allow_redirects=True)
print("reject 页面", r.status_code, "提示:", "已放弃" in r.text)
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
print("pending:", dict(con.execute("select status from ingest_pending where rid=?", (newid,)).fetchone()))
print("资源:", dict(con.execute("select parse_status,question_count,parse_msg from resources where id=?", (newid,)).fetchone()))
print("题数(应为0):", con.execute("select count(*) from questions where resource_id=?", (newid,)).fetchone()[0])
con.close()
print("测试卷号:", newid)
