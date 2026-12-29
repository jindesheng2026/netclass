# -*- coding: utf-8 -*-
import sqlite3, os, sys, re, csv, time
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
DB=r"data\app.db"
c=sqlite3.connect(DB,timeout=900000); c.execute("PRAGMA busy_timeout=900000")
c.row_factory=sqlite3.Row

# 填空位：纯空括号 / 下划线（不含小问编号）
BLANK=re.compile(r'（\s*）|\(\s*\)|＿+|____+')
# 多问编号：(1) （1） ① 等
SUBQ=re.compile(r'[（(]\s*[1-9]\s*[)）]|[①②③④⑤⑥⑦⑧⑨]')
# 解答过程：解：/解 答：/列式
PROC=re.compile(r'解\s*[：:]\s*由|解\s*[：:]\s*原式|答\s*[：:]|列式|证明')
MULTI=re.compile(r'[；;]|见解析|见详解|证明见|略')

t0=time.time()
rowsA=c.execute("""SELECT id,resource_id,seq,stem,answer,analysis,pickable,has_answer
  FROM questions WHERE qtype='solve' AND (
  stem LIKE '%（）%' OR stem LIKE '%()%' OR stem LIKE '%____%' OR stem LIKE '%＿＿%')""").fetchall()
A=[]
for r in rowsA:
    s=r['stem'] or ''; a=(r['answer'] or '').strip(); ana=r['analysis'] or ''
    if not BLANK.search(s): continue
    if SUBQ.search(s): continue            # 多问解答题
    if PROC.search(ana): continue          # 带列式解答过程
    if MULTI.search(a): continue
    if len(a)>20: continue
    A.append(r)
print("A 收紧后命中:",len(A),"在池:",sum(1 for x in A if x['pickable']==1))

rowsB=c.execute("""SELECT id,resource_id,seq,analysis,pickable,has_answer
  FROM questions WHERE analysis LIKE '%题型%' OR analysis LIKE '%考点%'""").fetchall()
SECT=re.compile(r'^\s*(题型|考点|知识点|专题)\s*[一二三四五六七八九十\d]+')
B=[]
for r in rowsB:
    ana=(r['analysis'] or '').rstrip()
    if not ana: continue
    last=ana.split('\n')[-1].strip()
    if SECT.match(last): B.append(r)
print("B 末行标题残文:",len(B),"在池:",sum(1 for x in B if x['pickable']==1))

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

# 本题所属卷子台账：rid 737818 内被误判 solve 的填空题
volA=[r for r in A if r['resource_id']==737818]
with open(r"data\export\solve混入填空_本卷台账_20261216.csv","w",encoding="utf-8-sig",newline="") as f:
    w=csv.writer(f); w.writerow(["题id","卷id","seq","在池","有答案","答案","题干前100"])
    for r in volA:
        w.writerow([r['id'],r['resource_id'],r['seq'],r['pickable'],r['has_answer'],
                    (r['answer'] or '')[:24],(r['stem'] or '').replace('\n',' ')[:100]])
print("本卷命中:",len(volA))

print("\n--- A 样例 12 ---")
for r in A[:12]:
    print(f"#{r['id']} seq{r['seq']} pk={r['pickable']} ans={(r['answer'] or '')[:16]!r} | {(r['stem'] or '')[:55].replace(chr(10),' ')}")
print("\n总耗时",round(time.time()-t0,1))
c.close()
