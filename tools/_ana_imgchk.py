# -*- coding: utf-8 -*-
"""解析(analysis)字段同款体检：未闭合标记、图在不在自己卷目录"""
import os, re, sqlite3, collections
os.chdir(r"E:\jin\netclass")
SOLID = re.compile(r"【IMG:([^】]+)】")
ALT = (".png", ".jpg", ".jpeg", ".wmf", ".emf")
c = sqlite3.connect(r"data/app.db")
rows = c.execute("SELECT id, resource_id, analysis FROM questions WHERE analysis LIKE '%【IMG%'").fetchall()
st = collections.Counter()
miss_list = []
for qid, rid, ana in rows:
    st["解析带图"] += 1
    pos = [m.start() for m in re.finditer("【IMG", ana)]
    for i, s in enumerate(pos):
        e = pos[i + 1] if i + 1 < len(pos) else len(ana)
        if "】" not in ana[s:e]:
            st["未闭合"] += 1
            break
    for fn in SOLID.findall(ana):
        root = os.path.splitext(fn)[0]
        if any(os.path.exists(os.path.join("data/media", str(rid), root + e)) for e in ALT):
            continue
        m = re.match(r"p(\d+)_", fn)
        src = os.path.join("data/media", m.group(1)) if m else ""
        found = any(os.path.exists(os.path.join(src, root + e)) for e in ALT) if src else False
        st["缺图_可捞" if found else "缺图_无源"] += 1
        miss_list.append([qid, rid, fn, "可捞" if found else "无源"])
print(dict(st))
import csv
with open(r"data\export\解析图修复_名单.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["题目id", "试卷rid", "文件名", "来源"])
    w.writerows(miss_list)
