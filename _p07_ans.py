# -*- coding: utf-8 -*-
import sqlite3, os, json, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.row_factory=sqlite3.Row
rows=list(c.execute("SELECT * FROM (SELECT bucket,id,rid,seq,answer,ha,fin,reasons,opts FROM _p07_tmp)")) if False else []

# 重读分流 CSV 关联库内答案状态
import csv as _csv
data={}
with open(r"data\export\_p07_分流_20261216.csv",encoding="utf-8-sig") as f:
    for x in _csv.DictReader(f): data[int(x['id'])]=x

ids=list(data)
ph=",".join("?"*len(ids))
lib={r['id']:r for r in c.execute(f"SELECT id,answer,stem,analysis,has_answer,resource_id FROM questions WHERE id IN ({ph})",ids)}

def ans_state(a):
    a=(a or "").strip()
    if not a: return "空"
    if a in ("见试题解答内容","见解析","略","见答案",""): return "占位符"
    if "【IMG:" in a: return "答案图"
    return "有效"

from collections import defaultdict
stat=defaultdict(lambda:defaultdict(int))
for qid,x in data.items():
    L=lib[qid]
    b=x['bucket']; stat[b]['n']+=1
    stat[b][ans_state(L['answer'])]+=1
    if L['analysis'] and L['analysis'].strip(): stat[b]['有解析']+=1
    else: stat[b]['无解析']+=1

for b in ("clean_candidate","manual","rebuild"):
    print(b,dict(stat[b]))

# clean_candidate 里答案状态明细 + 与同卷重复
print("\n=== clean_candidate 答案为 空/占位符/答案图 的题 ===")
cnt=0
for qid,x in data.items():
    if x['bucket']!="clean_candidate": continue
    L=lib[qid]
    if ans_state(L['answer'])!="有效":
        cnt+=1
        if cnt<=15: print(qid,ans_state(L['answer']),L['answer'][:20],"|",x['opts'][:50])
print("合计:",cnt)
c.close()
