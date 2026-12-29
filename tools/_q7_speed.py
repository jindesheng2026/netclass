import os, sys, re, time, sqlite3
os.chdir(r"E:\jin\netclass")
from PIL import Image
import numpy as np
c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
IMG_RE = re.compile(r"【IMG:([^】]+)】")

def classify(p):
    im = Image.open(p).convert("RGB")
    a = np.asarray(im)
    h, w, _ = a.shape
    mean = a.mean(axis=2)
    thresh = ((mean >= 230) & (mean <= 248)).mean(axis=1) > 0.55
    t = thresh.astype(np.int8)
    d = np.diff(np.concatenate(([0], t, [0])))
    st = np.flatnonzero(d == 1); en = np.flatnonzero(d == -1)
    glen, gs, ge = 0, 0, 0
    if len(st):
        lens = en - st
        k = int(np.argmax(lens))
        glen, gs, ge = int(lens[k]), int(st[k]), int(en[k])
    red = ((a[:, :, 0] > 130) & (a[:, :, 1] < 120) & (a[:, :, 2] < 120))
    redn = int(red.sum())
    if gs >= 40 and glen >= 60 and int(red[gs:].sum()) > max(120, w * 0.04):
        upper_dark = int((mean[:gs] < 110).sum())
        return ("A" if upper_dark > w * 0.002 else "B"), gs, glen, redn
    if gs < 40 and glen >= h * 0.7 and redn > max(200, w * h * 0.002):
        return "B", gs, glen, redn
    return None, gs, glen, redn

rows = c.execute("SELECT id, resource_id, stem FROM questions WHERE stem LIKE '%【IMG:%' LIMIT 500").fetchall()
t0 = time.time(); n = 0
for q in rows:
    for fn in IMG_RE.findall(q["stem"]):
        p = os.path.join(r"data\media", str(q["resource_id"]), fn)
        if os.path.exists(p):
            try:
                classify(p); n += 1
            except Exception: pass
dt = time.time() - t0
print("500 题 / %d 图 用时 %.1f 秒 → 全库 457,188 题约 %.0f 分钟" % (n, dt, dt / 500 * 457188 / 60))
c.close()
