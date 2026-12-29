# -*- coding: utf-8 -*-
import csv, sqlite3, re, collections
rows = [r for r in csv.DictReader(open(r"E:\jin\netclass\data\export\数理化体检_20261205.csv", encoding="utf-8-sig")) if r["问题类型"] == "题干空壳"]
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
SRC = re.compile(r"^(?:（[^）]{4,60}）|\([^)]{4,60}\))")
# 只留「题号+分值」型空壳
SCORE = re.compile(r"^[\s\d\.．、（）()分共本题\+\-]*$")
hollow = []
for r in rows:
    st = c.execute("select stem from questions where id=?", (int(r["题id"]),)).fetchone()[0] or ""
    s = SRC.sub("", st)
    s = re.sub(r"【IMG:[^】]*】", "", s)
    if not s.strip(): continue
    if SCORE.match(s) and re.search(r"\d", s):
        hollow.append((r["题id"], r["卷id"], r["seq"], r["学科"], st[:40]))
print("题号+分值型空壳", len(hollow), "卷", len(set(h[1] for h in hollow)))
for h in hollow[:8]: print("   qid%s rid%s %r" % (h[0], h[1], h[4]))
p = r"E:\jin\netclass\data\export\数理化_vacuous.csv"
with open(p, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f); w.writerow(["题id","卷id","seq","学科","题干"]); w.writerows(hollow)
print("->", p)
