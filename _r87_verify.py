# -*- coding: utf-8 -*-
import sqlite3, os, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
for qid in (2129341,1968495):
    r=c.execute("SELECT id,seq,qtype,stem,answer,analysis,has_answer,pickable,is_final,opts_bad FROM questions WHERE id=?",(qid,)).fetchone()
    print("="*60); print(qid,r['qtype'],"ha",r['has_answer'],"pk",r['pickable'],"fin",r['is_final'],"bad",r['opts_bad'])
    print("stem:",r['stem']); print("ans:",r['answer']); print("ana:",(r['analysis'] or '')[:120])
n=c.execute("SELECT COUNT(*) n FROM _r87_bak").fetchone()['n']
print("\n_r87_bak rows",n)
for f in ("方程组大括号下标拍平候选_20261216.csv","方程括号前丢系数候选_20261216.csv"):
    p="data/export/"+f
    rows=list(csv.DictReader(open(p,encoding="utf-8-sig")))
    print(f,len(rows),"在池",sum((x.get('inpool')=='1') for x in rows))
c.close()
