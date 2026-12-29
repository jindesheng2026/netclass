# -*- coding: utf-8 -*-
import csv, sqlite3, re, collections
rows = [r for r in csv.DictReader(open(r"E:\jin\netclass\data\export\数理化体检_20261205.csv", encoding="utf-8-sig")) if r["问题类型"] == "题干空壳"]
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
SRC = re.compile(r"^(?:（[^）]{4,60}）|\([^)]{4,60}\))")
real = lambda t: sum(1 for ch in t if ch.isalnum())
GAP = re.compile(r"[：:]\s*[，,、。．]")          # 冒号后直接标点 = 内容缺失
cat = collections.Counter(); real_hollow = []
for r in rows:
    st = c.execute("select stem from questions where id=?", (int(r["题id"]),)).fetchone()[0] or ""
    s = SRC.sub("", st)
    s = re.sub(r"【IMG:[^】]*】", "", s)
    s = re.sub(r"[\s\.．，,、；;：:_（）()\-—＝=＋+×÷\d]", "", s)
    if real(s) < 4:
        if GAP.search(st) or real(s) < 2:
            cat["真空壳"] += 1; real_hollow.append(r)
        else:
            cat["纯算式短题"] += 1
    else:
        cat["有实际文字"] += 1
print(dict(cat))
print("真空壳", len(real_hollow), "卷", len(set(x["卷id"] for x in real_hollow)))
for x in real_hollow[:10]:
    st = c.execute("select stem from questions where id=?", (int(x["题id"]),)).fetchone()[0]
    print("  qid%s %r" % (x["题id"], st[:70]))
