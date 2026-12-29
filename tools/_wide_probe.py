import sys, os, sqlite3, json, random
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app

c = sqlite3.connect(r"data/app.db")
rows = c.execute("select id, images, stem from questions where pickable=1 and images like '%png%' limit 6000").fetchall()
random.seed(5)
random.shuffle(rows)
found = []
for qid, imgs, stem in rows:
    try:
        arr = json.loads(imgs or "[]")
    except Exception:
        continue
    for fn in arr[:2]:
        try:
            w, h = app._img_px(qid, fn)
        except Exception:
            continue
        if w >= 1200 and h and h / float(w) < 0.55 and h >= 100:
            s, r = app._img_ink(qid, fn)
            found.append((qid, fn, w, h, round(h / float(w), 2), s, r))
            break
    if len(found) >= 12:
        break
print("命中 %d" % len(found))
for f in found:
    print("  #%s %-20s %dx%d h/w=%.2f segs=%d ink=%.2f" % f)
