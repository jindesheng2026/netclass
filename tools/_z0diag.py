# -*- coding: utf-8 -*-
import os, csv, datetime, collections
rows = list(csv.DictReader(open(r"E:\jin\netclass\data\export\图片体检_全量_20261205.csv", encoding="utf-8-sig")))
z = [r for r in rows if r["问题"]=="0字节"]
per = collections.defaultdict(list)
for r in z: per[r["卷id"]].append(r["题图"])
print("卷      文件                     0字节mtime        目录最新正常图mtime  目录图数")
for rid, fns in per.items():
    d = r"E:\jin\netclass\data\media\%s" % rid
    allf = [n for n in os.listdir(d) if n.lower().endswith((".png",".jpg",".jpeg"))]
    others = [os.path.getmtime(os.path.join(d,n)) for n in allf if os.path.getsize(os.path.join(d,n))>0]
    om = datetime.datetime.fromtimestamp(max(others)).strftime("%Y-%m-%d %H:%M") if others else "-"
    for fn in fns[:2]:
        p = os.path.join(d,fn)
        t = datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M:%S")
        print("%-7s %-24s %-19s %-19s %d" % (rid, fn, t, om, len(allf)))
    if len(fns)>2: print("        本卷共 %d 张 0 字节: %s" % (len(fns), ",".join(fns)))
