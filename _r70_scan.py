# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, time
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
DB=r"data\app.db"
c=sqlite3.connect(DB,timeout=900000); c.execute("PRAGMA busy_timeout=900000")
c.row_factory=sqlite3.Row

BLANK=re.compile(r'（\s*）|\(\s*\)|＿+|____+|＿＿+')
SECT=re.compile(r'^\s*(题型|考点|知识点|专题)\s*[一二三四五六七八九十\d]+')
MULTI=re.compile(r'[；;]|见解析|见详解|证明见')

t0=time.time()
# ---- A: solve 混入填空 ----
rowsA=c.execute("""SELECT id,resource_id,seq,stem,answer,pickable,has_answer
  FROM questions WHERE qtype='solve' AND (
  stem LIKE '%（）%' OR stem LIKE '%()%' OR stem LIKE '%____%' OR stem LIKE '%＿＿%')""").fetchall()
print("A solve+填空位 粗筛:",len(rowsA),"耗时",round(time.time()-t0,1))
A=[]
for r in rowsA:
    s=r['stem'] or ''
    a=(r['answer'] or '').strip()
    if not BLANK.search(s): continue
    # 答案单值、非多问/见解析
    if MULTI.search(a): continue
    if len(a)>30: continue
    A.append(r)
print("A 命中(填空体+单值答案):",len(A),"在池:",sum(1 for x in A if x['pickable']==1))

# ---- B: analysis 末行小节标题 ----
t1=time.time()
rowsB=c.execute("""SELECT id,resource_id,seq,analysis,pickable,has_answer
  FROM questions WHERE analysis LIKE '%题型%' OR analysis LIKE '%考点%'""").fetchall()
print("B 粗筛含标题词:",len(rowsB),"耗时",round(time.time()-t1,1))
B=[]
for r in rowsB:
    ana=(r['analysis'] or '').rstrip()
    if not ana: continue
    last=ana.split('\n')[-1].strip()
    if SECT.match(last):
        B.append(r)
print("B 命中(末行标题残文):",len(B),"在池:",sum(1 for x in B if x['pickable']==1))

# 导出台账
os.makedirs(r"data\export",exist_ok=True)
with open(r"data\export\solve混入填空候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","seq","在池","有答案","答案","题干前100"])
    for r in A:
        w.writerow([r['id'],r['resource_id'],r['seq'],r['pickable'],r['has_answer'],
                    (r['answer'] or '')[:24],(r['stem'] or '').replace('\n',' ')[:100]])
with open(r"data\export\解析末行标题残文候选_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","seq","在池","有答案","末行残文"])
    for r in B:
        last=(r['analysis'] or '').rstrip().split('\n')[-1].strip()
        w.writerow([r['id'],r['resource_id'],r['seq'],r['pickable'],r['has_answer'],last[:60]])

print("\n--- A 样例 8 ---")
for r in A[:8]:
    print(f"#{r['id']} seq{r['seq']} pk={r['pickable']} ans={(r['answer'] or '')[:18]!r} | {(r['stem'] or '')[:60].replace(chr(10),' ')}")
print("\n--- B 样例 8 ---")
for r in B[:8]:
    last=(r['analysis'] or '').rstrip().split('\n')[-1].strip()
    print(f"#{r['id']} seq{r['seq']} pk={r['pickable']} | {last[:50]}")
print("\n总耗时",round(time.time()-t0,1))
c.close()
