# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
tot=c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
pk=c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
ob=c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0]
print("全库",tot,"pickable",pk,"opts_bad",ob)
rows=list(csv.DictReader(open(r"data\export\选项混入页眉页码残文候选_20261216.csv",encoding="utf-8-sig")))
ids={x['题id'] for x in rows}
print("台账行",len(rows),"去重",len(ids),"在池",sum(int(x['在池']) for x in rows))
print("本题在内:",'1945589' in ids)
c.close()
