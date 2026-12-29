# -*- coding: utf-8 -*-
import sqlite3, os, json, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row

ids=[r['id'] for r in c.execute("SELECT DISTINCT id FROM _p07_bak WHERE field='opts_bad'")]
ph=",".join("?"*len(ids))
rows=c.execute(f"SELECT id,resource_id,seq,qtype,stem,options,answer,analysis,has_answer,is_final FROM questions WHERE id IN ({ph})",ids).fetchall()

def has_priv(s):
    return any(0xE000 <= ord(ch) <= 0xF8FF for ch in s)
wpsbrace=re.compile(r"[ìíî]")
frag=re.compile(r"不等式|方程组|x\s*≤|x\s*=|E．|F．|OA|①|②|③|④|选填|解答题")
def stacked(o):
    return len(re.findall(r"[xyab]\b",o))>=3

bucket={"rebuild":[],"manual":[],"clean_candidate":[]}
for r in rows:
    opts=json.loads(r['options'] or "[]")
    reasons=[]
    for o in opts:
        s=str(o)
        if has_priv(s): reasons.append("cmap私用区乱码")
        if wpsbrace.search(s): reasons.append("大括号乱码残文")
        if frag.search(s): reasons.append("下题/题干残文")
        if stacked(s): reasons.append("碎片堆叠")
        if len(s)>40: reasons.append("选项超长")
    if "cmap私用区乱码" in reasons or "大括号乱码残文" in reasons:
        b="rebuild"
    elif reasons:
        b="manual"
    else:
        b="clean_candidate"
    bucket[b].append({"id":r['id'],"rid":r['resource_id'],"seq":r['seq'],"answer":r['answer'],
                       "ha":r['has_answer'],"fin":r['is_final'],
                       "opts":" | ".join(str(o)[:26] for o in opts),
                       "reasons":";".join(sorted(set(reasons)))})

for k,v in bucket.items():
    print(k,len(v))

out=r"data\export\_p07_分流_20261216.csv"
with open(out,"w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=["bucket","id","rid","seq","answer","ha","fin","reasons","opts"])
    w.writeheader()
    for k,v in bucket.items():
        for x in v:
            w.writerow({"bucket":k,**x})

print("\n--- clean_candidate 样本 ---")
for x in bucket["clean_candidate"][:15]: print(x['id'],x['answer'],"|",x['opts'][:80])
print("\n--- manual 样本 ---")
for x in bucket["manual"][:10]: print(x['id'],x['reasons'],"|",x['opts'][:80])
print("\n--- rebuild 样本 ---")
for x in bucket["rebuild"][:10]: print(x['id'],x['reasons'],"|",x['opts'][:80])
c.close()
