"""① 19 题图片文件缺失判废；② 抽样测「stem 引用的图全部 hide」规模。"""
import sqlite3, os, json, sys, time
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

c = sqlite3.connect(r"data/app.db")
APPLY = "--apply" in sys.argv

rows = c.execute("select id, resource_id, images from questions where pickable=1 and images<>'[]' and images is not null").fetchall()
miss = []
for qid, rid, imgs in rows:
    try:
        arr = json.loads(imgs)
    except Exception:
        continue
    for fn in arr:
        p = os.path.join(r"data/media", str(rid), fn)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            miss.append((qid, rid, fn))
            break
print("图片文件缺失 %d 题" % len(miss))
if APPLY and miss:
    for qid, rid, fn in miss:
        c.execute("update questions set pickable=0, cond_reason='配图文件缺失' where id=?", (qid,))
    c.commit()
    print("已判废")

# hide 抽样
sub = c.execute("select id, stem from questions where pickable=1 and stem like '%【IMG:%' limit 3000").fetchall()
t = time.time()
allhide = 0
for qid, stem in sub:
    fns = app.IMG_RE.findall(stem)[:3]
    if not fns:
        continue
    ks = [app._img_kind(qid, fn) for fn in fns]
    if ks and all(k == "hide" for k in ks):
        allhide += 1
print("抽样 %d 题（%.1fs），stem 引用图全部 hide：%d" % (len(sub), time.time() - t, allhide))
