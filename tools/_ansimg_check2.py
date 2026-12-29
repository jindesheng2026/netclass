# -*- coding: utf-8 -*-
"""答案图修复收尾复验：被恢复的 5 条 + 被清空的样本 + 40 道带图答案页面"""
import os, re, sqlite3, random
os.chdir(r"E:\jin\netclass")
import requests
IMG = re.compile(r"【IMG:([^】]+)】")
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username": "web_t", "password": "zhycsz59", "next": "/"},
       timeout=20)
c = sqlite3.connect(r"data/app.db")
for qid in (1268437, 1516726, 2082006, 2082031, 2088129):
    a = c.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or ""
    print("题%s 长%d 图%d 尾=%r" % (qid, len(a), len(IMG.findall(a)), a[-45:]))

rows = c.execute("SELECT id, resource_id FROM questions WHERE answer LIKE '%【IMG%'").fetchall()
random.seed(21)
bad = 0
for qid, rid in random.sample(rows, 40):
    body = s.get("http://127.0.0.1:8000/q/" + str(qid), timeout=25).text
    if "【IMG" in body:
        bad += 1
        print("✗ 题%s 页面仍有裸标记" % qid)
print("抽 40 道带图答案，裸标记 %d" % bad)

empty = c.execute("SELECT COUNT(*) FROM questions WHERE has_answer=0 AND resource_id IN "
                  "(SELECT resource_id FROM questions WHERE id IN (1268437,1516726,2082006,2082031,2088129))"
                  ).fetchone()[0]
print("同卷待补答案题数(参考)", empty)
