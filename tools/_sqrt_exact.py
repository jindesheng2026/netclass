# -*- coding: utf-8 -*-
import sqlite3, re, collections, csv
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\矢量根号丢失_20261205.csv", encoding="utf-8-sig")))
print("候选", len(rows))
hit = []
for r in rows:
    qid = int(r["题id"])
    st, op, al, an = c.execute("select stem, options, answer, analysis from questions where id=?", (qid,)).fetchone()
    body = (st or "") + "\n" + (op or "")
    txt = (al or "") + "\n" + (an or "")
    rads = set(re.findall(r"√\s*\(?\s*(\d{1,4})", txt))
    if not rads: continue
    for n in rads:
        if re.search(r"-\s{0,2}" + re.escape(n) + r"(?!\d)", body):
            hit.append([qid, r["卷id"], r["seq"], r["文件类型"], (st or "")[:80].replace("\n"," "), "√"+n, (al or "")[:60].replace("\n"," ")])
            break
print("数字对上的", len(hit), "题，卷", len(set(h[1] for h in hit)))
for h in hit[:10]: print("  qid%s 题干:%r  ← √%s" % (h[0], h[4], h[5]))
p = r"E:\jin\netclass\data\export\矢量根号丢失_20261205.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["题id","卷id","seq","文件类型","题干","缺失符号","解析片段"]); w.writerows(hit)
print("->", p)
