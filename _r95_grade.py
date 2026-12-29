# -*- coding: utf-8 -*-
import csv, sqlite3, os, json, re
from collections import Counter, defaultdict
OUT=r"E:\jin\netclass\data\export"; DB=r"E:\jin\netclass\data\app.db"
rows=list(csv.DictReader(open(os.path.join(OUT,"_p07_回源台账_20261216.csv"),encoding="utf-8-sig")) if False else csv.DictReader(open(os.path.join(OUT,"_p07_回源台账_20261216.csv"),encoding="utf-8-sig")))
rows=[r for r in rows if r["档位"]=="A_优先核对"]
con=sqlite3.connect(DB); con.row_factory=sqlite3.Row; cur=con.cursor()
def broken(s):
    s=str(s).strip()
    if len(s)<=1: return True
    if re.fullmatch(r"[=+\-−/<>≤≥≤≥（）()\s.·×÷xyXYaAbBmn0-9]+",s) and not re.search(r"[一-龥A-Za-z]",s):
        # 纯符号数字堆，缺文字/变量结构
        return len(re.findall(r"\d",s))>=3
    return False
grade=Counter(); ridc=Counter(); clean=[]
detail=[]
for r in rows:
    q=cur.execute("SELECT id,resource_id,seq,stem,options,answer FROM questions WHERE id=?",(r["id"],)).fetchone()
    if not q: continue
    try: o=json.loads(q["options"] or "[]")
    except: o=[]
    nb=sum(1 for x in o if broken(x))
    n=len(o)
    if n==4 and nb==0: g="0残缺-候选回池"
    elif nb<=1: g="1残缺"
    elif nb<=2: g="2残缺"
    else: g="3+残缺"
    grade[g]+=1; ridc[q["resource_id"]]+=1
    detail.append((q["id"],q["resource_id"],q["seq"],g,nb,q["answer"]))
    if g=="0残缺-候选回池": clean.append(q["id"])
print("残缺分级:",dict(grade))
print("涉及卷数:",len(ridc)," top10:",ridc.most_common(10))
print("\n候选回池(0残缺)题数:",len(clean))
print(clean[:30])
# 落分级台账
p=os.path.join(OUT,"_r95_A档残缺分级_20261216.csv")
with open(p,"w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["id","rid","seq","grade","broken_opts","answer"])
    w.writerows(detail)
print("台账:",p)
con.close()
