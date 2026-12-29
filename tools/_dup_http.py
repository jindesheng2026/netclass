# -*- coding: utf-8 -*-
import sys, json, sqlite3, re
sys.path.insert(0, r"E:\jin\netclass")
import requests, ingest
B = "http://127.0.0.1:8000"
s = requests.Session()
r = s.post(B + "/login", data={"username": "web_t", "password": "zhycsz59"}, timeout=20)
print("login", r.status_code)

r = s.get(B + "/teacher/review", timeout=20)
print("列表", r.status_code, "含待确认:", "待确认" in r.text, "| 出现的卷:", "738869" in r.text)

r = s.get(B + "/teacher/review/738869", timeout=20)
print("详情", r.status_code, "含重复对照:", "库中已有" in r.text, "| 含确认按钮:", "确认入库" in r.text)

r = s.get(B + "/teacher", timeout=30)
print("工作台", r.status_code, "含待确认卡:", "待确认入库" in r.text)

r = s.post(B + "/teacher/review/738869/confirm", timeout=120, allow_redirects=True)
print("确认", r.status_code, "提示入库:", "已入库" in r.text)

con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory = sqlite3.Row
row = con.execute("select status,nq,n_dup decided from ingest_pending where rid=738869").fetchone()
print("pending:", dict(row))
nq = con.execute("select count(*) from questions where resource_id=738869").fetchone()[0]
nfp = con.execute("select count(*) from question_fp where qid in (select id from questions where resource_id=738869)").fetchone()[0]
res = con.execute("select parse_status,question_count,answer_count,pickable from resources where id=738869").fetchone()
print("入库题数=%d 指纹=%d 资源=%s" % (nq, nfp, dict(res)))
print("指纹总数:", con.execute("select count(*) from question_fp").fetchone()[0])
con.close()
