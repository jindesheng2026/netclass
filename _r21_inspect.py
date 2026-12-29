# -*- coding: utf-8 -*-
import json, re
MATH_CHAR = re.compile(r'[√∠∥⊥△∽≤≥≠≈]')
FRAC = re.compile(r'\)/\(')
TIGHT = re.compile(r'[A-Za-z0-9]\||\|[A-Za-z0-9]')
old = json.load(open(r"E:\jin\netclass\data\_r14_oldonly.json", encoding="utf-8"))
buckets = {"符号": [], "分式": [], "紧贴": [], "列差>1": [], "无特征": []}
for qid, field, blk in old:
    txt = " ".join(blk)
    txt = re.sub(r'【IMG:[^】]*】', '', txt)
    w = [len(b.split('|')) for b in blk]
    if MATH_CHAR.search(txt): buckets["符号"].append((qid, field, blk))
    elif FRAC.search(txt): buckets["分式"].append((qid, field, blk))
    elif TIGHT.search(txt): buckets["紧贴"].append((qid, field, blk))
    elif max(w)-min(w)>1: buckets["列差>1"].append((qid, field, blk))
    else: buckets["无特征"].append((qid, field, blk))
for k, v in buckets.items():
    print(k, len(v))
print("\n=== 符号桶抽查 25 ===")
for qid, field, blk in buckets["符号"][:25]:
    print(qid, field, blk)
