# -*- coding: utf-8 -*-
import os, json, sqlite3, csv
c = sqlite3.connect(r"E:\jin\netclass\data\app.db")
p = r"E:\jin\netclass\data\export\图片体检_全量_20261205.csv"
with open(p, encoding="utf-8-sig") as f:
    rd = csv.reader(f); head = next(rd); rows = list(rd)
i_type = head.index("问题"); i_rid = head.index("卷id"); i_fn = head.index("题图")
miss = [r for r in rows if r[i_type]=="文件缺失"]
print("文件缺失 %d 张，分布卷: %s" % (len(miss), sorted(set(r[i_rid] for r in miss))))
for r in miss[:20]:
    rid, fn = r[i_rid], r[i_fn]
    d = r"E:\jin\netclass\data\media\%s" % rid
    names = os.listdir(d) if os.path.isdir(d) else []
    hit = fn in names
    print("%-6s %-22s 存在=%s | 目录内同尾名: %s" % (rid, fn, hit, [n for n in names if n.endswith(fn.split("_")[-1])][:3]))
# 0字节 情况：看几个卷的 0 字节文件
z = [r for r in rows if r[i_type]=="0字节"]
print("\n0字节 %d 张，分布卷: %s" % (len(z), sorted(set(r[i_rid] for r in z))))
for r in z[:25]:
    rid, fn = r[i_rid], r[i_fn]
    full = r"E:\jin\netclass\data\media\%s\%s" % (rid, fn)
    sz = os.path.getsize(full) if os.path.exists(full) else -1
    print("%-6s %-26s 实际=%s" % (rid, fn, sz))
