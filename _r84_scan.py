# -*- coding: utf-8 -*-
import sqlite3, os, sys, json, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row

# 大题标题模式：中文数字序号 + 顿号/点 + 标题 + （共 N 小题）
pat_title=re.compile(r"[一二三四五六七八九十]+[、．.][^\s]{2,}（共\s*\d+\s*小题）")
# 兜底：选项内出现「（共 …… 小题）」
pat_cnt=re.compile(r"[（(]\s*共\s*\d+\s*小题")

rows=[]; total=0; inpool=0
for r in c.execute("""SELECT q.id,q.resource_id,q.seq,q.qtype,q.options,q.answer,q.has_answer,q.pickable,q.is_final,
 r.dup_of,q.opts_bad,q.stem FROM questions q LEFT JOIN resources r ON q.resource_id=r.id"""):
    total+=1
    try: opts=json.loads(r['options'] or "[]")
    except Exception: continue
    if not isinstance(opts,list): continue
    hit=None
    for o in opts:
        if not isinstance(o,str): continue
        if pat_title.search(o) or pat_cnt.search(o):
            hit=o; break
    if not hit: continue
    inpool_flag=(r['has_answer']==1 and r['pickable']==1 and r['is_final']==1
                 and r['dup_of'] is None and (r['opts_bad'] or 0)==0)
    rows.append({
        "id":r['id'],"rid":r['resource_id'],"seq":r['seq'],"qtype":r['qtype'],
        "inpool":1 if inpool_flag else 0,
        "hit_opt":hit[:200],"answer":r['answer'],
        "stem":(r['stem'] or "")[:80].replace("\n"," ")
    })
    if inpool_flag: inpool+=1

print("total",total,"candidates",len(rows),"inpool",inpool)
out=r"data\export\选项混入大题标题候选_20261216.csv"
with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["id","rid","seq","qtype","inpool","hit_opt","answer","stem"])
    w.writeheader(); w.writerows(rows)
print("saved",out)
c.close()
