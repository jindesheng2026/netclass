# -*- coding: utf-8 -*-
import csv, os, sqlite3
os.chdir(r"E:\jin\netclass")
rows=[x for x in csv.DictReader(open(r"data\export\讲义段落混入题干候选_20261216.csv",encoding="utf-8-sig")) if x['body_hit']=='1']
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for x in rows:
    if x['subject'] not in ("数学","物理","化学"):
        r=c.execute("SELECT stem,answer FROM questions WHERE id=?",(x['id'],)).fetchone()
        print("="*16,"#",x['id'],x['subject'],x['qtype'],"inpool",x['inpool'])
        print((r['stem'] or "")[:260].replace("\n"," / "))
c.close()
