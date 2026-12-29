# -*- coding: utf-8 -*-
"""重启后确认：答案里的图真的渲染成 <img>，而不是被 hide"""
import os, csv, re
os.chdir(r"E:\jin\netclass")
import requests
s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username": "web_t", "password": "zhycsz59", "next": "/"},
       timeout=20)
IMG = re.compile(r"【IMG:([^】]+)】")
rows = list(csv.DictReader(open(r"data\export\答案覆盖_残缺修正_最终.csv", encoding="utf-8-sig")))
picked = [x for x in rows if IMG.findall(x["覆盖后答案"])][:8]
bad = 0
for x in picked:
    qid, rid = x["题目id"], x["试卷rid"]
    body = s.get("http://127.0.0.1:8000/q/" + qid, timeout=25).text
    n_img = len(re.findall(r'/media/%s/' % rid, body))
    n_tok = len(IMG.findall(x["覆盖后答案"]))
    if "【IMG" in body or n_img < n_tok:
        bad += 1
        print("✗ 题%s 页面图%d / 应有%d 残留%s" % (qid, n_img, n_tok, "【IMG" in body))
    else:
        print("✓ 题%s 页面图%d / 应有%d" % (qid, n_img, n_tok))
print("异常", bad)
