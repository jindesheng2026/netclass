# -*- coding: utf-8 -*-
"""统计回填答案里引用的图片标记，在试卷自己的 media 目录里是否存在（render_q 按试卷 rid 找图）"""
import os, csv, re, collections
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:([^】]+)】")
rows = list(csv.DictReader(open(r"data\export\答案反查_回填明细.csv", encoding="utf-8-sig")))
st = collections.Counter()
miss_pairs = []
for r in rows:
    fm = IMG.findall(r["答案卷给出的答案"])
    if not fm:
        continue
    st["有图答案条"] += 1
    std, ans = int(r["试卷rid"]), int(r["答案卷rid"])
    miss = []
    for fn in fm:
        root, ext = os.path.splitext(fn)
        if not any(os.path.exists(os.path.join("data/media", str(std), root + e))
                   for e in (ext, ".png", ".wmf", ".emf")):
            miss.append(fn)
    if miss:
        st["有条缺图"] += 1
        st["缺图张数"] += len(miss)
        src_ok = all(any(os.path.exists(os.path.join("data/media", str(ans), os.path.splitext(f)[0] + e))
                         for e in (os.path.splitext(f)[1], ".png", ".wmf", ".emf")) for f in miss)
        st["源可捞" if src_ok else "源也缺"] += 1
        miss_pairs.append([std, ans, r["题目id"], len(miss), src_ok])
print(dict(st))
with open(r"data\_ansov_media.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["试卷rid", "答案卷rid", "题目id", "缺图张数", "源有图"])
    w.writerows(miss_pairs)
