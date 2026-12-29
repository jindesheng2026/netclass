"""配图不可用（快速版）：只读文件头，不做像素解码。
判据：stem 引用的图全部满足「缺失 / 0 字节 / 极小碎图 / 空白条」→ 判废。
"""
import sqlite3, os, sys, csv, time, datetime
from PIL import Image

APPLY = "--apply" in sys.argv
os.chdir(r"E:\jin\netclass")
DB = r"data/app.db"
OUT = r"data/export/配图不可用_名单.csv"

c = sqlite3.connect(DB)
rows = c.execute("select id, resource_id, stem from questions where pickable=1 and stem like '%【IMG:%'").fetchall()
print("待扫 %d" % len(rows), flush=True)

import re
IMG_RE = re.compile(r"【IMG:([^】]+)】")
t0 = time.time()
bad = []
for i, (qid, rid, stem) in enumerate(rows):
    fns = IMG_RE.findall(stem)[:4]
    if not fns:
        continue
    useless = 0
    for fn in fns:
        base = os.path.splitext(fn)[0]
        p = os.path.join("data/media", str(rid), base + ".png")
        if not os.path.exists(p) or os.path.getsize(p) < 300:
            p2 = os.path.join("data/media", str(rid), fn)
            if not os.path.exists(p2) or os.path.getsize(p2) < 300:
                useless += 1; continue
            p = p2
        try:
            with Image.open(p) as im:
                w, h = im.size
            if w <= 30 or h <= 18:
                useless += 1
        except Exception:
            useless += 1
    if useless == len(fns):
        bad.append((qid, rid, fns[0]))
    if i % 50000 == 0 and i:
        print("  %d / %d  bad=%d  %.0fs" % (i, len(rows), len(bad), time.time() - t0), flush=True)

print("配图不可用 %d 题（%.0fs）" % (len(bad), time.time() - t0), flush=True)
with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["题号", "资源", "首图"]); w.writerows(bad)

if APPLY:
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("CREATE TABLE IF NOT EXISTS manual_block(qid INTEGER PRIMARY KEY, reason TEXT, ts TEXT)")
    for qid, rid, fn in bad:
        c.execute("INSERT OR REPLACE INTO manual_block(qid,reason,ts) VALUES(?,?,?)", (qid, "配图不可用", ts))
    c.commit()
    print("已写 manual_block")
