# -*- coding: utf-8 -*-
"""从「题干空壳」清单里分离「真空壳（公式空心）」——按 20261205 体检 CSV 重算"""
import csv, sqlite3, re, collections, json
rows = [r for r in csv.DictReader(open(r"E:\jin\netclass\data\export\数理化体检_20261205.csv", encoding="utf-8-sig")) if r["问题类型"] == "题干空壳"]
print("题干空壳清单", len(rows), "条")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
SRC = re.compile(r"^(?:（[^）]{4,60}）|\([^)]{4,60}\))")
real = lambda t: sum(1 for ch in t if ch.isalnum())
GAP = re.compile(r"[：:]\s*[，,、。．]")
cat = collections.Counter(); real_hollow = []; gone = 0
for r in rows:
    row = c.execute("select id, resource_id, seq, stem, pickable from questions where id=?", (int(r["题id"]),)).fetchone()
    if not row:
        gone += 1
        continue
    qid, rid, seq, st, pickable = row
    st = st or ""
    s = SRC.sub("", st)
    s = re.sub(r"【IMG:[^】]*】", "", s)
    s = re.sub(r"[\s\.．，,、；;：:_（）()\-—＝=＋+×÷\d]", "", s)
    if real(s) < 4:
        if GAP.search(st) or real(s) < 2:
            cat["真空壳"] += 1
            real_hollow.append({"qid": qid, "rid": rid, "seq": seq, "pickable": pickable, "stem": st[:90]})
        else:
            cat["纯算式短题"] += 1
    else:
        cat["有实际文字"] += 1
print(dict(cat), "| 题已不存在", gone)
print("真空壳", len(real_hollow), "题 /", len({x['rid'] for x in real_hollow}), "卷")
print("其中 pickable=1:", sum(1 for x in real_hollow if x["pickable"] == 1))
print("科目：待补")
json.dump(real_hollow, open(r"E:\jin\netclass\data\_hollow_pure.json", "w", encoding="utf-8"), ensure_ascii=False)
for x in real_hollow[:12]:
    print("  q" + str(x["qid"]) + " 卷" + str(x["rid"]) + " seq" + str(x["seq"]) + " | " + x["stem"].replace("\n", " / "))
