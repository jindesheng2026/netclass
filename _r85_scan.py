# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
# 显式包裹：__答案__（下划线内非空、非纯下划线）
pat=re.compile(r"__([^_].*?)__")
rows=[]; inpool=0
for r in c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.has_answer,q.pickable,q.is_final,r.dup_of,q.opts_bad
 FROM questions q LEFT JOIN resources r ON q.resource_id=r.id"""):
    if r['qtype']!='fill': continue
    s=r['stem'] or ""
    m=pat.search(s)
    if not m: continue
    inner=m.group(1).strip()
    if not inner: continue
    flag=(r['has_answer']==1 and r['pickable']==1 and r['is_final']==1 and r['dup_of'] is None and (r['opts_bad'] or 0)==0)
    rows.append({"id":r['id'],"rid":r['resource_id'],"seq":r['seq'],"inpool":1 if flag else 0,
                 "filled":inner[:40],"answer":(r['answer'] or "")[:40],"stem":s[:90].replace("\n"," ")})
    if flag: inpool+=1
print("wrapped candidates",len(rows),"inpool",inpool)
out=r"data\export\填空答案填进空里候选_20261216.csv"
with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["id","rid","seq","inpool","filled","answer","stem"])
    w.writeheader(); w.writerows(rows)
c.close()
