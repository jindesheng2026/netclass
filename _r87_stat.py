# -*- coding: utf-8 -*-
import sqlite3, os, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
tot=c.execute("SELECT COUNT(*) n FROM questions").fetchone()['n']
bad=c.execute("SELECT COUNT(*) n FROM questions WHERE COALESCE(opts_bad,0)<>0").fetchone()['n']
pk=c.execute("SELECT COUNT(*) n FROM questions WHERE pickable=1 AND is_final=1 AND COALESCE(opts_bad,0)=0 AND dup_of IS NULL").fetchone()['n'] if False else None
print("total",tot,"opts_bad",bad)

# A 台账：大括号/下标拍平乱码（承接 D457/D461，本轮标记 D477 复核）
import re
brace=re.compile(r'[íîìï]')
A=[]
for r in c.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,has_answer,pickable,is_final,opts_bad FROM questions"):
    blob=(r['stem'] or '')+(r['analysis'] or '')+(r['answer'] or '')
    if brace.search(blob):
        inpool=int(r['pickable'] or 0)==1 and int(r['is_final'] or 0)==1 and int(r['opts_bad'] or 0)==0
        A.append((r['id'],r['resource_id'],r['seq'],r['qtype'],r['has_answer'],r['pickable'],r['is_final'],int(inpool),(r['stem'] or '')[:80].replace("\n"," ")))
with open(r"data\export\方程组大括号下标拍平候选_20261216.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","qtype","ha","pk","fin","inpool","stem"]); w.writerows(A)
print("A 乱码",len(A),"在池",sum(x[7] for x in A))
c.close()
