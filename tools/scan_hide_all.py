"""全库扫：可进卷且 stem 引用的图全部 hide/缺失 → 判废（写 manual_block）。"""
import sqlite3, os, sys, json, csv, time
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

APPLY = "--apply" in sys.argv
DB = r"data/app.db"
OUT = r"data/export/配图不可用_名单.csv"

c = sqlite3.connect(DB)
rows = c.execute("select id, resource_id, stem from questions where pickable=1 and stem like '%【IMG:%'").fetchall()
print("待扫 %d" % len(rows), flush=True)

t0 = time.time()
bad = []
import traceback
for i, (qid, rid, stem) in enumerate(rows):
    fns = app.IMG_RE.findall(stem)[:4]
    if not fns:
        continue
    try:
        ks = [app._img_kind(rid, fn) for fn in fns]
    except Exception:
        continue
    if ks and all(k == "hide" for k in ks):
        bad.append((qid, rid, fns[0]))
    if i % 20000 == 0 and i:
        print("  %d / %d  bad=%d  %.0fs" % (i, len(rows), len(bad), time.time() - t0), flush=True)

print("全 hide %d 题（%.0fs）" % (len(bad), time.time() - t0), flush=True)
with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f); w.writerow(["题号", "资源", "首图"]); w.writerows(bad)

if APPLY:
    c.execute("CREATE TABLE IF NOT EXISTS manual_block(qid INTEGER PRIMARY KEY, reason TEXT, ts TEXT)")
    import datetime
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for qid, rid, fn in bad:
        c.execute("INSERT OR REPLACE INTO manual_block(qid,reason,ts) VALUES(?,?,?)", (qid, "配图不可用", ts))
    c.commit()
    print("已写 manual_block")
