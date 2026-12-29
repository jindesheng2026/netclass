# -*- coding: utf-8 -*-
"""把答案卷引用的图搬进试卷自己的 media 目录（render_q 按试卷 rid 找图，跨卷引用必然 404）
位图按原扩展名搬（.png/.jpg/.jpeg），矢量图另外搬 .wmf/.emf 供字号计算
用法：python tools\_ansov_copy.py [--write]
"""
import os, sys, csv, re, shutil, json, time
os.chdir(r"E:\jin\netclass")
IMG = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
WRITE = "--write" in sys.argv

rows = list(csv.DictReader(open(r"data\export\答案反查_回填明细.csv", encoding="utf-8-sig")))
st = {"条": 0, "图": 0, "复制": 0, "已有": 0, "源缺": 0}
miss, done = [], set()
for r in rows:
    fm = IMG.findall(r["答案卷给出的答案"])
    if not fm:
        continue
    std, ans = int(r["试卷rid"]), int(r["答案卷rid"])
    st["条"] += 1
    dstd, dans = os.path.join("data/media", str(std)), os.path.join("data/media", str(ans))
    for fn in fm:
        root = os.path.splitext(fn)[0]
        st["图"] += 1
        if any(os.path.exists(os.path.join(dstd, root + e)) for e in ALT):
            st["已有"] += 1
            continue
        if (std, root) in done:
            continue
        found = [e for e in ALT if os.path.exists(os.path.join(dans, root + e))]
        if not found:
            st["源缺"] += 1
            miss.append([std, ans, fn])
            continue
        done.add((std, root))
        st["复制"] += 1
        if WRITE:
            os.makedirs(dstd, exist_ok=True)
            for e in found:
                q = os.path.join(dstd, root + e)
                if not os.path.exists(q):
                    shutil.copy2(os.path.join(dans, root + e), q)

print(st)
with open(r"data\_ansov_copy.txt", "w", encoding="utf-8") as f:
    for m in miss:
        f.write("%s\n" % m)
if WRITE:
    with open(r"data\backup\答案图搬入_清单_%s.csv" % time.strftime("%Y%m%d_%H%M%S"),
              "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["试卷rid", "文件基名"])
        for s, root in sorted(done):
            w.writerow([s, root])
print("源缺 %d" % len(miss))
