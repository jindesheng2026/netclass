# -*- coding: utf-8 -*-
import sqlite3, json
c = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
c.execute("PRAGMA busy_timeout=900000")
cur = c.cursor()
clean = json.load(open(r"E:\jin\netclass\data\_p11_clean.json", encoding="utf-8"))
ans_ok = [x for x in clean if x[2] and x[2].strip()]
print("有答案:", len(ans_ok), " 无答案:", len(clean)-len(ans_ok))
for x in ans_ok[:6]:
    qid, rid, ans, lens, arr, stem = x
    r = cur.execute("SELECT name,path FROM resources WHERE id=?", (rid,)).fetchone()
    print("="*26)
    print(qid, "rid", rid, "ans", repr(ans))
    print("卷:", r[0] if r else None)
    for y in arr:
        print("   ", repr(y[:60]))
