# -*- coding: utf-8 -*-
import sqlite3, os, re, csv
os.chdir(r"E:\jin\netclass")
c=sqlite3.connect(r"data/app.db",timeout=900000); c.row_factory=sqlite3.Row

# 桶1：题干被求数丢失——以空格 + 的(立方根/平方根/算术平方根/相反数/倒数) 开头
lead=re.compile(r"^\s*的(立方根|平方根|算术平方根|相反数|倒数|绝对值)")
# 桶2：解析分式三行散落——同一行/邻行出现孤立单数字分子分母
frag=re.compile(r"\d\s+\d")
# 答案只剩单个数字（分式分子分母拍平后丢一边）
ans_single=re.compile(r"^\s*[0-9]+[．.。]?\s*$")

rows1=[]; rows2=[]
for r in c.execute("SELECT id,resource_id,seq,qtype,stem,answer,analysis,has_answer,is_final FROM questions WHERE qtype IN ('fill','solve')"):
    stem=(r["stem"] or "").strip()
    if lead.search(stem):
        rows1.append((r["id"],r["resource_id"],r["seq"],r["qtype"],r["answer"],stem[:50]))
    ana=r["analysis"] or ""
    if ans_single.search(r["answer"] or "") and frag.search(ana) and ("平方根" in ana or "立方根" in ana):
        rows2.append((r["id"],r["resource_id"],r["seq"],r["qtype"],r["answer"],stem[:40]))

print("桶1 题干被求数丢失:",len(rows1))
print("桶2 答案单数字+解析分式散落:",len(rows2))

for name,rows in [("根式题干被求数丢失候选_20261216.csv",rows1),("根式答案分式散落候选_20261216.csv",rows2)]:
    out=os.path.join("data","export",name)
    with open(out,"w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f); w.writerow(["id","rid","seq","qtype","answer","stem"])
        w.writerows(rows)
    print("->",name,len(rows))
c.close()
