import sqlite3, csv, sys, re, json
sys.stdout.reconfigure(encoding="utf-8")
con=sqlite3.connect(r"E:\jin\netclass\data\app.db"); con.row_factory=sqlite3.Row
fw=set(int(r["题号"]) for r in csv.DictReader(open(r"E:\jin\netclass\data\export\_fw_badop_20261206.csv",encoding="utf-8-sig")))
print("命中总数:", len(fw))
rows=con.execute("select id,seq,qtype,stem,options from questions where resource_id=737012 order by seq").fetchall()
print("\n上海卷 737012 剩 %d 题：" % len(rows))
for r in rows:
    tag="【命中】" if r["id"] in fw else "       "
    print("%s #%s seq%s %s | %s" % (tag, r["id"], r["seq"], r["qtype"], (r["stem"] or "")[:90].replace("\n"," / ")))
# 命中集里带完整答案的比例、题型分布
from collections import Counter
c=Counter()
for qid in fw:
    q=con.execute("select qtype, has_answer from questions where id=?",(qid,)).fetchone()
    c[(q["qtype"], q["has_answer"])]+=1
print("\n命中集题型/有无答案:", dict(c))
