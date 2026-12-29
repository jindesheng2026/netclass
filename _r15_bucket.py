# -*- coding: utf-8 -*-
import json, re, sys, os
sys.path.insert(0, r"E:\jin\netclass"); os.chdir(r"E:\jin\netclass")
MATH_CHAR = re.compile(r'[√²³πθ∠∥⊥△∽≤≥≠≈]')
FRAC = re.compile(r'\)/\(')
TIGHT = re.compile(r'[A-Za-z0-9]\||\|[A-Za-z0-9]')
data = json.load(open(r"E:\jin\netclass\data\_r14_oldonly.json", encoding="utf-8"))
print("old_only 总数:", len(data))
buck = {"列差>1合并表头": [], "公式护栏拦": [], "其他": []}
for qid, field, blk in data:
    rows = [b.split('|') for b in blk]
    w = [len(r) for r in rows]; n=max(w)
    txt = re.sub(r'【IMG:[^】]*】', '', "\n".join(blk))
    math = bool(MATH_CHAR.search(txt) or FRAC.search(txt) or TIGHT.search(txt) or len(re.findall(r'[a-z]',txt))>4)
    if n-min(w)>1:
        buck["列差>1合并表头"].append((qid,field,w))
    elif math:
        buck["公式护栏拦"].append((qid,field,w,blk[:2]))
    else:
        buck["其他"].append((qid,field,w,blk[:2]))
for k,v in buck.items():
    print("="*8, k, len(v))
    for x in v[:10]: print("  ", x)
