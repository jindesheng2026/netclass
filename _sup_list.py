# -*- coding: utf-8 -*-
"""上标丢失候选清单（只出不改）：options/stem 里 x2/x3/x4 裸写，排除 IMG 文件名"""
import sys, re, json, os, csv
sys.path.insert(0, r"E:\jin\netclass")
import db

PAT = re.compile(r"(?<![0-9a-zA-Z])[0-9]*x([234])(?![0-9])")
IMGSEG = re.compile(r"【IMG:[^】]*】")
SUP = {"2": "\u00b2", "3": "\u00b3", "4": "\u2074"}
rows = []
for r in db.qall("select q.id,q.resource_id,q.seq,q.options,q.stem,r.name from questions q "
                 "join resources r on r.id=q.resource_id where q.pickable=1 and "
                 "(q.options like '%x2%' or q.options like '%x4%' or q.stem like '%x2%' or q.stem like '%x4%')"):
    for fld, txt, idx in (("options", r["options"], None), ("stem", r["stem"], None)):
        if not txt:
            continue
        clean = IMGSEG.sub("", txt)
        for m in PAT.finditer(clean):
            seg = clean[max(0, m.start() - 14): m.end() + 14].replace("\n", " ")
            sug = seg.replace("x" + m.group(1), "x" + SUP[m.group(1)])
            rows.append([r["id"], r["resource_id"], r["seq"], fld, seg, sug, r["name"][:40]])
p = r"E:\jin\netclass\data\export\上标丢失候选_20261214.csv"
with open(p, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["题号", "卷ID", "题序", "字段", "上下文", "疑似修正", "卷名"])
    w.writerows(rows)
print(p, len(rows), "行", round(os.path.getsize(p) / 1024), "KB")
