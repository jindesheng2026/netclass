# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, time
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
c=sqlite3.connect(r"data\app.db",timeout=900000); c.execute("PRAGMA busy_timeout=900000")
c.row_factory=sqlite3.Row
t0=time.time()
rows=c.execute("""SELECT id,resource_id rid,seq,qtype,stem,answer,pickable,has_answer
  FROM questions WHERE stem LIKE '%方程组%'""").fetchall()
IMG=re.compile(r'【IMG:|【FIG:')
# 真方程行：含 = 且两侧含字母变量
EQLINE=re.compile(r'[A-Za-z]\s*=|=\s*[A-Za-z]')
A=[]; noimg=0
for r in rows:
    s=r['stem'] or ''
    if IMG.search(s): continue
    noimg+=1
    eqs=[ln for ln in s.split('\n') if '=' in ln]
    neq=s.count('=')
    if neq<2 and EQLINE.search(s):
        A.append(r)
print("无图方程组题:",noimg," 单方程残行真候选:",len(A),
      " 在池:",sum(1 for x in A if x['pickable']==1),"耗时",round(time.time()-t0,1))

with open(r"data\export\方程组题干残缺候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","seq","题型","在池","有答案","答案","题干前120"])
    for r in A:
        w.writerow([r['id'],r['rid'],r['seq'],r['qtype'],r['pickable'],r['has_answer'],
                    (r['answer'] or '')[:24],(r['stem'] or '').replace('\n',' ')[:120]])
print("\n--- 样例 15 ---")
for r in A[:15]:
    print(f"#{r['id']} seq{r['seq']} {r['qtype']} pk={r['pickable']} ans={(r['answer'] or '')[:14]!r} | {(r['stem'] or '')[:58].replace(chr(10),' ')}")
c.close()
