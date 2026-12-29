# -*- coding: utf-8 -*-
"""覆盖后复验：抽 20 条被覆盖的题，验 /q/<id> 200、无裸 【IMG 残留、答案引用的图全部 200"""
import os, csv, re, random
os.chdir(r"E:\jin\netclass")
import requests
BASE = "http://127.0.0.1:8000"
s = requests.Session()
s.post(BASE + "/login", data={"username": "web_t", "password": "zhycsz59", "next": "/"},
       timeout=20)
IMG = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg")
rows = list(csv.DictReader(open(r"data\export\答案覆盖_残缺修正明细.csv", encoding="utf-8-sig")))
random.seed(9)
bad = 0
for x in random.sample(rows, 20):
    rid, qid = x["试卷rid"], x["题目id"]
    p = s.get(BASE + "/q/" + qid, timeout=25)
    body = p.text
    left = "【IMG" in body
    codes = []
    for fn in IMG.findall(x["覆盖后答案"]):
        ext = os.path.splitext(fn)[1].lower()
        nm = os.path.splitext(fn)[0] + (".png" if ext in (".wmf", ".emf") else ext)
        if nm.lower().endswith((".wmf", ".emf")):
            nm = os.path.splitext(fn)[0] + ".png"
        codes.append(s.get("%s/media/%s/%s" % (BASE, rid, nm), timeout=15).status_code)
    if p.status_code != 200 or left or any(c != 200 for c in codes):
        bad += 1
        print("✗ 卷%s 题%s 页%s 残留%s 图%s" % (rid, qid, p.status_code, left, codes))
print("抽验 20 条，异常 %d" % bad)
