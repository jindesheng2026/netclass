# -*- coding: utf-8 -*-
import json, sqlite3
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
jia = json.load(open(r"E:\jin\netclass\data\_p12_jia.json", encoding="utf-8"))
print("形态甲:", len(jia))
for x in jia:
    qid, rid, ans, lens, arr, stem = x
    print("-"*22)
    print(qid, "rid", rid, "ans", repr(ans))
    for y in arr:
        print("   ", repr(y[:72]))
