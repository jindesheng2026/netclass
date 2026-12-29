# -*- coding: utf-8 -*-
import sqlite3, os, csv
from collections import defaultdict
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
data={}
with open(r"data\export\_p07_分流_20261216.csv",encoding="utf-8-sig") as f:
    for x in csv.DictReader(f): data[int(x['id'])]=x
ids=list(data); ph=",".join("?"*len(ids))
lib={r['id']:r for r in c.execute(f"SELECT id,answer,analysis,has_answer FROM questions WHERE id IN ({ph})",ids)}

def ans_state(a):
    a=(a or "").strip()
    if not a: return "空"
    if a in ("见试题解答内容","见解析","略","见答案"): return "占位符"
    if "【IMG:" in a: return "答案图"
    return "有效"

agg=defaultdict(lambda:defaultdict(int))
for qid,x in data.items():
    L=lib[qid]; b=x['bucket']; st=ans_state(L['answer'])
    agg[b]['n']+=1; agg[b][st]+=1
    if L['analysis'] and L['analysis'].strip(): agg[b]['有解析']+=1
    else: agg[b]['无解析']+=1
    if st=="有效" and L['analysis'] and L['analysis'].strip(): agg[b]['答案+解析齐全']+=1

for b in ("clean_candidate","manual","rebuild"):
    print(b,dict(agg[b]))

# 回写答案状态列
with open(r"data\export\_p07_分流_20261216.csv",encoding="utf-8-sig",newline="") as f:
    rows=list(csv.DictReader(f)); cols=rows[0].keys()
for r in rows:
    L=lib[int(r['id'])]; r['ans_state']=ans_state(L['answer'])
    r['has_ana']="1" if (L['analysis'] and L['analysis'].strip()) else "0"
with open(r"data\export\_p07_分流_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(cols)+["ans_state","has_ana"]); w.writeheader(); w.writerows(rows)
print("\nCSV 已回写 ans_state / has_ana")
c.close()
