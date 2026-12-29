# -*- coding: utf-8 -*-
import sqlite3, json, random, collections
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
roll = set(json.load(open(r"E:\jin\netclass\data\export\_ha_rollback_20261205.json"))["ids"])
ok = [x for x in json.load(open(r"E:\jin\netclass\data\export\_ha_fix_20261205.json"))["ids"] if x not in roll]
ph = ",".join("?"*len(ok))
rows = c.execute("select id, qtype, stem, answer from questions where id in (%s) and qtype='solve'" % ph, ok).fetchall()
random.seed(3)
for r in random.sample(rows, 6):
    print("\n[%s] ans=%r" % (r[0], r[3][:60]))
    print("  stem:", (r[2] or "")[:100].replace("\n"," "))
