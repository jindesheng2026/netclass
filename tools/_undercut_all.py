# -*- coding: utf-8 -*-
"""合并两段（1-5 / 6-10）欠切扫描并汇总。输出 data\export\欠切_汇总.csv"""
import csv, sys, collections
sys.stdout.reconfigure(encoding="utf-8")
files = [(r"E:\jin\netclass\data\export\欠切_扫描.csv", "1-5"),
         (r"E:\jin\netclass\data\export\欠切_扫描_6_10.csv", "6-10")]
allrows = []
for f, seg in files:
    for r in csv.DictReader(open(f, encoding="utf-8-sig")):
        r["seg"] = seg
        allrows.append(r)
print("合计扫描:", len(allrows))
agg = collections.defaultdict(lambda: {"n": 0, "q": 0, "re": 0, "gain": 0})
for r in allrows:
    a = agg[r["verdict"]]
    a["n"] += 1
    a["q"] += int(r["q"] or 0)
    a["re"] += int(r["re_good"] or 0)
    a["gain"] += int(r["est_gain"] or 0)
for k, v in sorted(agg.items(), key=lambda x: -x[1]["n"]):
    print("%-11s 卷%5d 库内%6d 重解%7d 可回收%6d" % (k, v["n"], v["q"], v["re"], v["gain"]))

ok = [r for r in allrows if r["verdict"] == "reparse_ok"]
print("\n可重解合计: %d 卷 | 库内 %d 题 -> 重解 %d 题 | 净增 %d"
      % (len(ok), sum(int(r["q"]) for r in ok), sum(int(r["re_good"]) for r in ok),
         sum(int(r["est_gain"]) for r in ok)))
print("按段:", dict(collections.Counter(r["seg"] for r in ok)))
print("按学科:", dict(collections.Counter(r["subject"] for r in ok)))
af = [r for r in allrows if r["verdict"] == "answerfile"]
print("判为答案/答题卷:", len(af), "卷 | 学科", dict(collections.Counter(r["subject"] for r in af)))
out = open(r"E:\jin\netclass\data\export\欠切_汇总.csv", "w", encoding="utf-8-sig", newline="")
w = csv.writer(out)
w.writerow(["rid", "name", "subject", "seg", "q", "a", "status", "maxnum", "re_q", "re_good",
            "est_gain", "verdict"])
for r in sorted(allrows, key=lambda x: (x["verdict"] != "reparse_ok", -int(x["est_gain"] or 0))):
    w.writerow([r["rid"], r["name"], r["subject"], r["seg"], r["q"], r["a"], r["status"],
                r["maxnum"], r["re_q"], r["re_good"], r["est_gain"], r["verdict"]])
out.close()
print("写出 data\\export\\欠切_汇总.csv")
