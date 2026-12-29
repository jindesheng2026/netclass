# -*- coding: utf-8 -*-
"""回填答案引用的图片：源目录里有没有 png，没有 png 只有 wmf 的有多少"""
import os, csv, re, collections
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:([^】]+)】")
st = collections.Counter()
files = set()
for r in csv.DictReader(open(r"data\export\答案反查_回填明细.csv", encoding="utf-8-sig")):
    ans = int(r["答案卷rid"])
    for fn in IMG.findall(r["答案卷给出的答案"]):
        files.add((ans, fn))
for ans, fn in files:
    root, ext = os.path.splitext(fn)
    d = os.path.join("data/media", str(ans))
    has_png = os.path.exists(os.path.join(d, root + ".png"))
    has_vec = any(os.path.exists(os.path.join(d, root + e)) for e in (".wmf", ".emf"))
    st["png" if has_png else ("vec_only" if has_vec else "none")] += 1
    if ext.lower() in (".wmf", ".emf"):
        st["ext_vec"] += 1
print("引用图文件", len(files), dict(st))
