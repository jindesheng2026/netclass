# -*- coding: utf-8 -*-
import sqlite3, json, sys, csv
sys.stdout.reconfigure(encoding="utf-8")
c = sqlite3.connect(r"E:\jin\netclass\data\app.db"); c.row_factory = sqlite3.Row
rids = [737615, 730523, 35619, 35988]
out = []
for rid in rids:
    r = c.execute("select id,name,subject,question_count from resources where id=?", (rid,)).fetchone()
    print("\n=== %s %s [%s] 题数 %s" % (rid, r["name"], r["subject"], r["question_count"]))
    for q in c.execute("select id,seq,qtype,stem,options,answer,txt_bad from questions where resource_id=? order by seq", (rid,)):
        stem = (q["stem"] or "").replace("\n", " / ")
        opts = q["options"] or "[]"
        try: n = len(json.loads(opts))
        except Exception: n = -1
        print("  #%s seq%s %s opts=%d bad=%s | %s" % (q["id"], q["seq"], q["qtype"], n, q["txt_bad"], stem[:88]))
        out.append([rid, q["id"], q["seq"], q["qtype"], n, q["txt_bad"], stem[:200], (q["answer"] or "")[:60]])
p = r"E:\jin\netclass\data\export\四卷20题_明细_20261206.csv"
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["卷号","题号","题序","题型","选项数","txt_bad","题干","答案"]); w.writerows(out)
print("\n清单 ->", p, len(out), "行")
