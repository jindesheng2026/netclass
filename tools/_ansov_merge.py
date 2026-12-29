# -*- coding: utf-8 -*-
"""合并两批覆盖明细 → 最终交付 CSV，并抽 25 条验页面"""
import os, csv, re, random, sqlite3
os.chdir(r"E:\jin\netclass")
import requests
IMG = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
conn = sqlite3.connect(r"data/app.db")

a = list(csv.DictReader(open(r"data\export\答案覆盖_第1批_229条.csv", encoding="utf-8-sig")))
b = list(csv.DictReader(open(r"data\export\答案覆盖_残缺修正明细.csv", encoding="utf-8-sig")))
rows = []
for x in a + b:
    qid = int(x["题目id"])
    now = (conn.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or "").strip()
    rows.append([x["题目id"], x["试卷rid"], x["答案卷rid"], x["seq"], x["判据"],
                 x["原答案"].replace("\n", " "), now.replace("\n", " "), len(IMG.findall(now))])
with open(r"data\export\答案覆盖_残缺修正_最终.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题目id", "试卷rid", "答案卷rid", "seq", "判据", "原答案", "覆盖后答案", "答案图数"])
    w.writerows(rows)
print("合并", len(rows), "条")

s = requests.Session()
s.post("http://127.0.0.1:8000/login", data={"username": "web_t", "password": "zhycsz59", "next": "/"},
       timeout=20)
random.seed(13)
bad = 0
for x in random.sample(rows, 25):
    qid, rid = x[0], x[1]
    p = s.get("http://127.0.0.1:8000/q/" + qid, timeout=25)
    body = p.text
    left = "【IMG" in body
    codes = []
    for fn in IMG.findall(x[6]):
        ext = os.path.splitext(fn)[1].lower()
        nm = os.path.splitext(fn)[0] + ".png" if ext in (".wmf", ".emf") else fn
        codes.append(s.get("http://127.0.0.1:8000/media/%s/%s" % (rid, nm), timeout=15).status_code)
    missfile = [fn for fn in IMG.findall(x[6])
                if not any(os.path.exists(os.path.join("data/media", rid, os.path.splitext(fn)[0] + e))
                           for e in ALT)]
    if p.status_code != 200 or left or any(c != 200 for c in codes) or missfile:
        bad += 1
        print("✗ 卷%s 题%s 页%s 残留%s 图%s 缺文件%s" % (rid, qid, p.status_code, left, codes, missfile[:2]))
print("抽验 25 条，异常 %d" % bad)
