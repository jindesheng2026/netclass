# -*- coding: utf-8 -*-
import sqlite3, json, csv
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
roll = set(json.load(open(r"E:\jin\netclass\data\export\_ha_rollback_20261205.json"))["ids"])
ok = [x for x in json.load(open(r"E:\jin\netclass\data\export\_ha_fix_20261205.json"))["ids"] if x not in roll]
out = r"E:\jin\netclass\data\export\答案未标记已修复_20261205.csv"
with open(out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["题id","卷id","seq","学科","题型","答案","题干摘要"])
    for i in range(0, len(ok), 500):
        part = ok[i:i+500]
        ph = ",".join("?"*len(part))
        for r in c.execute("select q.id,q.resource_id,q.seq,r2.subject,q.qtype,q.answer,q.stem from questions q join resources r2 on q.resource_id=r2.id where q.id in (%s)" % ph, part):
            w.writerow([r[0],r[1],r[2],r[3],r[4],(r[5] or "")[:80],(r[6] or "")[:80].replace("\n"," ")])
print("CSV", out, len(ok))
