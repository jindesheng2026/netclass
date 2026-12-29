import sqlite3, sys, os, time
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

c = sqlite3.connect(r"data/app.db")
sub = c.execute("select id, resource_id, stem from questions where pickable=1 and stem like '%【IMG:%' limit 800").fetchall()
t = time.time(); allhide = 0; sample = []
for qid, rid, stem in sub:
    fns = app.IMG_RE.findall(stem)[:3]
    if not fns:
        continue
    ks = [app._img_kind(rid, fn) for fn in fns]
    if ks and all(k == "hide" for k in ks):
        allhide += 1
        if len(sample) < 6:
            sample.append((qid, rid, fns[0]))
print("抽样 %d（%.1fs）全 hide %d" % (len(sub), time.time() - t, allhide))
print(sample)
print("1293185 图:", [(fn, app._img_kind(27677, fn)) for fn in ["p27677_063.png", "p27677_064.png", "p27677_065.png"]])
