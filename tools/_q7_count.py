import os, sys, re, time, sqlite3
os.chdir(r"E:\jin\netclass")
from PIL import Image
import numpy as np
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
rows = c.execute("SELECT COUNT(*) n FROM questions WHERE stem LIKE '%【IMG:%'").fetchone()
print("全库 stem 含 【IMG:】 的题:", rows["n"])
n = c.execute("SELECT COUNT(*) n FROM questions WHERE stem LIKE '%【IMG:%' AND pickable=1").fetchone()
print("其中在池:", n["n"])

IMG_RE = re.compile(r"【IMG:([^】]+)】")
samp = c.execute("SELECT id, resource_id, stem FROM questions WHERE stem LIKE '%【IMG:%' LIMIT 300").fetchall()
tot = 0
for q in samp:
    tot += len(IMG_RE.findall(q["stem"]))
print("300 题共 %d 图，均 %.1f" % (tot, tot / 300.0))

t0 = time.time()
ok = 0
for q in samp[:300]:
    for fn in IMG_RE.findall(q["stem"]):
        p = os.path.join(r"data\media", str(q["resource_id"]), fn)
        if not os.path.exists(p): continue
        try:
            im = Image.open(p).convert("RGB")
            a = np.asarray(im)
            ok += 1
        except Exception:
            pass
print("读 %d 图耗时 %.1f 秒 → 全库约 %.0f 分钟" % (ok, time.time()-t0, (time.time()-t0)/max(1,ok)*(rows["n"]*1.0/300*tot/300*1.0)))
c.close()
