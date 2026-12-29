# -*- coding: utf-8 -*-
import sqlite3, os, sys, csv
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000)
tot=c.execute("SELECT COUNT(*) FROM questions").fetchone()[0]
pk=c.execute("SELECT COUNT(*) FROM questions WHERE pickable=1").fetchone()[0]
ob=c.execute("SELECT COUNT(*) FROM questions WHERE COALESCE(opts_bad,0)=1").fetchone()[0]
print("全库",tot,"pickable",pk,"opts_bad",ob)
with open(r"data\export\讲义段落混入题干候选_20261216.csv",encoding="utf-8-sig") as f:
    rows=list(csv.DictReader(f))
tight=[r for r in rows if r['body_hit']=='1']
print("台账行",len(rows),"收紧",len(tight),"在池",sum(int(r['inpool']) for r in tight))
print("本题在内:",any(r['id'] in('1271974','1272093') for r in rows))
c.close()
