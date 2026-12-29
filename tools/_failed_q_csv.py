# -*- coding: utf-8 -*-
"""导出 failed 残题删除名单"""
import json, csv, sys, glob, os
sys.stdout.reconfigure(encoding="utf-8")
p = sorted(glob.glob(r"E:\jin\netclass\data\backup\failed残题清理_*.json"))[-1]
d = json.load(open(p, encoding="utf-8"))["killed"]
out = r"E:\jin\netclass\data\export\failed残题_删除名单.csv"
with open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["qid", "rid", "seq", "qtype", "stem_len", "has_answer", "pickable", "stem_head"])
    for q in d:
        s = (q.get("stem") or "").replace("\n", " ")
        w.writerow([q["id"], q["resource_id"], q["seq"], q["qtype"], len(s), q["has_answer"], q["pickable"], s[:60]])
print("写出", out, len(d), "条")
