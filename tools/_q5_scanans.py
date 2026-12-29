import os, sys, re, json, random, sqlite3
os.chdir(r"E:\jin\netclass")
from PIL import Image
import numpy as np
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
IMG_RE = re.compile(r"【IMG:([^】]+)】")

def hit_ans(p):
    try:
        im = Image.open(p).convert("RGB")
    except Exception:
        return None
    a = np.asarray(im)
    h, w, _ = a.shape
    if h < 60 or w < 60:
        return False
    seg = a[int(h * 0.55):]
    grey = ((seg.mean(axis=2) >= 230) & (seg.mean(axis=2) <= 248)).mean()
    red = ((seg[:, :, 0] > 130) & (seg[:, :, 1] < 120) & (seg[:, :, 2] < 120)).sum()
    # 红字占比够 + 底下是浅灰块（不是纯白）
    return bool(grey > 0.55 and red > max(120, w * 0.05) and seg.mean() < 250)

rows = conn.execute("SELECT id, resource_id, stem FROM questions WHERE pickable=1 AND stem LIKE '%【IMG:%'").fetchall()
print("在池带图题", len(rows))
random.seed(7)
samp = random.sample(rows, min(1500, len(rows)))
tot = ok = miss = 0
hits = []
for q in samp:
    for fn in IMG_RE.findall(q["stem"]):
        p = os.path.join(r"data\media", str(q["resource_id"]), fn)
        if not os.path.exists(p):
            miss += 1; continue
        tot += 1
        r = hit_ans(p)
        if r:
            ok += 1
            hits.append((q["id"], q["resource_id"], fn))
print("抽样图数 %d（缺文件 %d）" % (tot, miss))
print("疑似含答案区 %d  占比 %.2f%%" % (ok, 100.0 * ok / max(1, tot)))
for x in hits[:8]:
    print("  #%s rid=%s %s" % x)
json.dump(hits, open(r"data/_q5_ansimg_sample.json", "w", encoding="utf-8"))
conn.close()
