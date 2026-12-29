# -*- coding: utf-8 -*-
"""汇总欠切扫描：按 verdict 统计卷数、库内题数、可回收题数、学科分布。"""
import csv, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\欠切_扫描.csv", encoding="utf-8-sig")))
print("总扫描:", len(rows))
agg = collections.defaultdict(lambda: {"n": 0, "q": 0, "gain": 0})
for r in rows:
    a = agg[r["verdict"]]
    a["n"] += 1
    a["q"] += int(r["q"] or 0)
    a["gain"] += int(r["est_gain"] or 0)
for k, v in sorted(agg.items(), key=lambda x: -x[1]["n"]):
    print("%-12s 卷%5d 库内题%6d 可回收%7d" % (k, v["n"], v["q"], v["gain"]))
ok = [r for r in rows if r["verdict"] == "reparse_ok"]
print("\n可重解卷 %d，库内现有 %d 题 -> 重解后 %d 题，净增 %d"
      % (len(ok), sum(int(r["q"]) for r in ok), sum(int(r["re_good"]) for r in ok),
         sum(int(r["est_gain"]) for r in ok)))
by = collections.Counter(r["subject"] for r in ok)
print("学科分布:", dict(by))
print("\n增益分布:")
g = collections.Counter()
for r in ok:
    gain = int(r["est_gain"])
    if gain <= 0:
        b = "0"
    elif gain <= 5:
        b = "1-5"
    elif gain <= 10:
        b = "6-10"
    elif gain <= 20:
        b = "11-20"
    else:
        b = "20+"
    g[b] += 1
print(dict(g))
print("\nTop 15 增益:")
for r in sorted(ok, key=lambda x: -int(x["est_gain"]))[:15]:
    print("  +%-4s %s 库内%s -> 重解%s | %s" % (r["est_gain"], r["rid"], r["q"], r["re_good"], r["name"][:44]))
