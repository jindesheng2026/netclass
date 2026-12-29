# -*- coding: utf-8 -*-
import sqlite3, os, json, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
# 本题形态：选项尾部串入大题标题（带 共N小题 / 满分 / 大题类型名）
pat=re.compile(r"[（(]\s*共\s*\d+\s*小题|[一二三四五六七八九十]+[、．.]\s*(选择|填空|判断|解答|作图|实验|计算|应用题)题")
rows=[]; inpool=0
for r in c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.options,q.has_answer,q.pickable,q.is_final,r.dup_of,q.opts_bad,q.answer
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
                 "inpool":1 if flag else 0,"hit_opt":hit[:220],"answer":r['answer']})
    if flag: inpool+=1
print("tight",len(rows),"inpool",inpool)
out=r"data\export\选项混入大题标题候选_20261216.csv"
with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["id","rid","seq","qtype","inpool","hit_opt","answer"])
    w.writeheader(); w.writerows(rows)
for x in rows:
    if x['inpool']: print("POOL",x['id'],x['seq'],x['hit_opt'][:80])
c.close()
