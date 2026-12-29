# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
tot=c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
pk=c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
ob=c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0]
print("全库",tot,"pickable",pk,"opts_bad",ob)
with open(r"data\export\方程组题干残缺候选_20261216.csv",encoding="utf-8-sig") as f:
    rows=list(csv.DictReader(f))
print("台账行",len(rows),"本题1953034在内:",any(r['题id']=='1953034' for r in rows))
c.close()
