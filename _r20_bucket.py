# -*- coding: utf-8 -*-
import json, re, sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
MATH_CHAR = re.compile(r'[√²³πθ∠∥⊥△∽≤≥≠≈]')
FRAC = re.compile(r'\)/\(')
TIGHT = re.compile(r'[A-Za-z0-9]\||\|[A-Za-z0-9]')
data = json.load(open(r"E:\jin\netclass\data\_r14_oldonly.json", encoding="utf-8"))
print("old_only:", len(data))
from collections import Counter
reason = Counter(); real_table_suspect = []
for qid, field, blk in data:
    rows=[b.split('|') for b in blk]
    w=[len(r) for r in rows]; n=max(w)
    txt = re.sub(r'【IMG:[^】]*】', '', "\n".join(blk))
    hits=[]
    if MATH_CHAR.search(txt): hits.append("符号")
    if FRAC.search(txt): hits.append("分式")
    if TIGHT.search(txt): hits.append("紧贴竖线")
    if n-min(w)>1: hits.append("列差>1")
    if not hits: hits.append("无特征(疑误拦)")
    for h in hits: reason[h]+=1
    if "无特征(疑误拦)" in hits:
        real_table_suspect.append((qid,field,w,blk[:2]))
print("命中分布:", dict(reason))
print("\n--- 无特征疑误拦 ---", len(real_table_suspect))
for x in real_table_suspect[:20]: print(x[0],x[1],x[2],x[3])
