# -*- coding: utf-8 -*-
import sqlite3, os, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
pat=re.compile(r"__([^_].*?)__")
bad_inner=re.compile(r"[_，。；、：\n【IMG]|，")
rows=[]; inpool=0
for r in c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.stem,q.answer,q.has_answer,q.pickable,q.is_final,r.dup_of,q.opts_bad
 FROM questions q LEFT JOIN resources r ON q.resource_id=r.id"""):
    if r['qtype']!='fill': continue
    s=r['stem'] or ""
    flagged=[]
    for m in pat.finditer(s):
        inner=m.group(1).strip()
        if not inner or len(inner)>15: continue
        if bad_inner.search(inner): continue
        flagged.append(inner)
    if not flagged: continue
    flag=(r['has_answer']==1 and r['pickable']==1 and r['is_final']==1 and r['dup_of'] is None and (r['opts_bad'] or 0)==0)
    rows.append({"id":r['id'],"rid":r['resource_id'],"seq":r['seq'],"inpool":1 if flag else 0,
                 "filled":" | ".join(flagged)[:60],"answer":(r['answer'] or "")[:40],
                 "stem":s[:90].replace("\n"," ")})
    if flag: inpool+=1
print("tight candidates",len(rows),"inpool",inpool)
out=r"data\export\填空答案填进空里候选_20261216.csv"
with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["id","rid","seq","inpool","filled","answer","stem"])
    w.writeheader(); w.writerows(rows)
for x in rows[:25]:
    print(x['id'],x['seq'],x['inpool'],"|",x['filled'],"|答",x['answer'][:18])
c.close()
