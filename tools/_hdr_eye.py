# -*- coding: utf-8 -*-
"""抽检：删行≥2 的样本，看有没有误删正文"""
import os, json, collections
os.chdir(r"E:\jin\netclass")
rows = json.load(open(r"data\_hdr_fix.json", encoding="utf-8"))
print("总命中", len(rows))
big = [r for r in rows if sum(len(v[2]) for v in r["chg"].values()) >= 2]
print("删≥2行:", len(big))
for r in big[:10]:
    for f, (old, new, rem) in r["chg"].items():
        print("\n--- 题%s(%s) 删%d行: %s" % (r["id"], f, len(rem), rem[:4]))
        print("  旧: %s" % old[:170].replace("\n", "⏎"))
        print("  新: %s" % new[:170].replace("\n", "⏎"))
# 具体看 1892640
for r in rows:
    if r["id"] == 1892640:
        for f, (old, new, rem) in r["chg"].items():
            print("\n*** 1892640 %s 删 %s" % (f, rem))
            print("新 answer:", repr(new))
            print("新 stem 尾:", repr(new[-40:]))
