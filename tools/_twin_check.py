# -*- coding: utf-8 -*-
import sqlite3, csv, glob, random, sys
sys.stdout.reconfigure(encoding="utf-8")
con = sqlite3.connect(r"E:\jin\netclass\data\app.db"); cur = con.cursor()
log = sorted(glob.glob(r"E:\jin\netclass\data\backup\_twin_fill_*.csv"))[-1]
rows = list(csv.DictReader(open(log, encoding="utf-8-sig")))
print("日志", len(rows), "行")
random.seed(2)
for r in random.sample(rows, 10):
    qid = int(r["qid"]); tid = int(r["src_qid"])
    a = cur.execute("select stem,qtype,answer,has_answer from questions where id=?", (qid,)).fetchone()
    b = cur.execute("select id,stem,answer from questions where id=?", (tid,)).fetchone()
    print("#%s [%s] 答=%s has=%s" % (qid, a[1], (a[2] or "")[:36].replace("\n"," "), a[3]))
    print("   题:%s" % (a[0] or "")[:50].replace("\n"," "))
    print("   源:%s 答=%s" % ((b[1] or "")[:44].replace("\n"," "), (b[2] or "")[:30]))
