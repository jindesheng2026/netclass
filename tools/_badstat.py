# -*- coding: utf-8 -*-
import csv, collections
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\硬错误图_57张清单_20261205.csv", encoding="utf-8-sig")))
bad = [r for r in rows if r["问题"] in ("0字节","无法打开")]
print("0字节+无法打开 匹配行 %d，去重题 %d，涉及卷 %s" % (len(bad), len(set(r["题id"] for r in bad)), sorted(set(r["卷id"] for r in bad))))
print("其中唯一图题 %d，多图题 %d" % (sum(1 for r in bad if r["图情况"]=="唯一图"), sum(1 for r in bad if r["图情况"]!="唯一图")))
for r in bad:
    if r["图情况"]=="唯一图": print("  唯一图:", r["题id"], r["卷id"], r["seq"], r["问题"], r["文件名"])
