# -*- coding: utf-8 -*-
import csv, re, os
ROOT=r"E:\jin\netclass"; EXP=os.path.join(ROOT,"data","export")
bad=[]; rows=[]
with open(os.path.join(EXP,"d521_roll_good.csv"),encoding="utf-8-sig") as f:
    for x in csv.DictReader(f):
        b=x["answer_new"].strip(); rows.append(x)
        head=b[0] if b else ""; tail=b[-1] if b else ""
        if re.match(r"^[：:，,、；;．。/）)】]",b) or re.search(r"[：:，,、；;（(【=+＋\-−×÷/]$",b):
            bad.append((x["qid"],repr(b[:50])))
print("清单",len(rows)," 悬空标点",len(bad))
for q,b in bad: print("  #%s %s"%(q,b))
