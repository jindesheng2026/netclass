# -*- coding: utf-8 -*-
import sqlite3, os, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
brace=re.compile(r'[íîìï]')
rows=[]; n=0
for r in c.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,has_answer,pickable,is_final,opts_bad,txt_bad,txt_reason FROM questions"):
    n+=1; blob=(r['stem'] or '')+(r['analysis'] or '')+(r['answer'] or '')
    if brace.search(blob):
        inpool = int(r['pickable'] or 0)==1 and int(r['is_final'] or 0)==1 and int(r['opts_bad'] or 0)==0
        rows.append((r['id'],r['resource_id'],r['seq'],r['qtype'],r['has_answer'],r['pickable'],r['is_final'],r['opts_bad'],int(inpool),(r['stem'] or '')[:55].replace("\n"," ")))
print("total",n,"乱码",len(rows),"在池",sum(x[8] for x in rows))
with open(r"data\export\_r87_scan_A_tight.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","qtype","ha","pk","fin","opts","inpool","stem"]); w.writerows(rows)
# 在池明细
pool=[x for x in rows if x[8]]
print("在池明细",len(pool))
for x in pool[:20]: print(x[0],x[1],x[2],x[3],x[9])
c.close()
