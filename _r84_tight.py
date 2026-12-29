# -*- coding: utf-8 -*-
import sqlite3, os, json, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
pat=re.compile(r"考点\s*\d+|题型\s*[一二三四五六七八九十0-9]|[一二三四五六七八九十]+[、．.]\s*(选择|填空|判断|解答|作图|实验|计算)题")
rows=[]; inpool=0
for r in c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.options,q.has_answer,q.pickable,q.is_final,r.dup_of,q.opts_bad
 FROM questions q LEFT JOIN resources r ON q.resource_id=r.id"""):
    try: opts=json.loads(r['options'] or "[]")
    except Exception: continue
    if not isinstance(opts,list): continue
    hit=None
    for o in opts:
        if isinstance(o,str) and pat.search(o): hit=o; break
    if not hit: continue
    flag=(r['has_answer']==1 and r['pickable']==1 and r['is_final']==1 and r['dup_of'] is None and (r['opts_bad'] or 0)==0)
    rows.append({"id":r['id'],"rid":r['resource_id'],"seq":r['seq'],"qtype":r['qtype'],
                 "inpool":1 if flag else 0,"hit_opt":hit[:200]})
    if flag: inpool+=1
print("variant candidates",len(rows),"inpool",inpool)
for x in rows: print(x['id'],x['seq'],x['inpool'],x['hit_opt'][:70])
c.close()
