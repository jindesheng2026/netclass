# -*- coding: utf-8 -*-
import csv, os, sys
os.chdir(r"E:\jin\netclass"); sys.path.insert(0,r"E:\jin\netclass")
rows=list(csv.DictReader(open(r"data\export\题段切分缺陷候选_20261216.csv",encoding="utf-8-sig")))
for sig in ("B_填空带选项","D_末尾混小节段名"):
    sub=[x for x in rows if x["信号"]==sig]
    print("="*20,sig,len(sub))
    for x in sub[:8]:
        print(f"#{x['题id']} rid{x['卷id']} seq{x['seq']} {x['题型']} | {x['截']}")
