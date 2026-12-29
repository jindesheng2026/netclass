# -*- coding: utf-8 -*-
"""检查覆盖写入的 229 条答案是否被候选表截断（候选表里只存了前 70 字）"""
import os, csv, sqlite3, collections
os.chdir(r"E:\jin\netclass")
full = {}
for r in csv.DictReader(open(r"data\export\答案反查_明细_raw.csv", encoding="utf-8-sig")):
    full[int(r["题目id"])] = (r["答案卷给出的答案"] or "").strip().replace("\n", " ")

fix = list(csv.DictReader(open(r"data\export\答案覆盖_残缺修正明细.csv", encoding="utf-8-sig")))
c = sqlite3.connect(r"data/app.db")
st = collections.Counter()
bad = []
for x in fix:
    qid = int(x["题目id"])
    now = (c.execute("SELECT answer FROM questions WHERE id=?", (qid,)).fetchone()[0] or "").strip()
    f = full.get(qid, "")
    if now == f:
        st["原样正确"] += 1
    elif f.startswith(now) and len(now) <= 70:
        st["被截断"] += 1
        bad.append([qid, now, f])
    else:
        st["其他不符"] += 1
        bad.append([qid, now, f])
print(dict(st))
with open(r"data\_ansov_fix.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["题目id", "库里现值", "答案卷全量"])
    w.writerows(bad)
print("待修", len(bad))
