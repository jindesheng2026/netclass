# -*- coding: utf-8 -*-
import sqlite3, os, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
r=c.execute("SELECT id,seq,qtype,stem,answer,analysis,has_answer,pickable,is_final,opts_bad FROM questions WHERE id=?",(2127097,)).fetchone()
print(r['id'],r['qtype'],"ha",r['has_answer'],"pk",r['pickable'],"fin",r['is_final'],"bad",r['opts_bad'])
print("stem:",r['stem'][:100])
print("ans:",r['answer'])
print("ana tail:",(r['analysis'] or '')[-60:])
n=c.execute("SELECT COUNT(*) n FROM _r88_bak").fetchone()['n']
print("_r88_bak rows",n)
for f in ("材料题尾板块标题候选_20261216.csv",):
    rows=list(csv.DictReader(open("data/export/"+f,encoding="utf-8-sig")))
    print(f,len(rows),"在池",sum(x['inpool']=='1' for x in rows))
c.close()
