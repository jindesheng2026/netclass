# -*- coding: utf-8 -*-
"""收紧判据后对已命中 2,990 张图重新分类。"""
import os, sys, json, glob
os.chdir(r"E:\jin\netclass")
from PIL import Image
import numpy as np


def classify(p):
    im = Image.open(p).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    h, w, _ = a.shape
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    neutral = (np.abs(R - G) < 8) & (np.abs(G - B) < 8) & (np.abs(R - B) < 8)
    grey = neutral & (R >= 228) & (R <= 248)
    # 红：正红（R 高、G/B 低、R-G 大），排除棕/橙/粉
    red = (R > 170) & (G < 110) & (B < 110) & ((R - G) > 80)
    thresh = grey.mean(axis=1) > 0.55
    t = thresh.astype(np.int8)
    d = np.diff(np.concatenate(([0], t, [0])))
    st = np.flatnonzero(d == 1); en = np.flatnonzero(d == -1)
    glen, gs = 0, 0
    if len(st):
        lens = en - st
        k = int(np.argmax(lens))
        glen, gs = int(lens[k]), int(st[k])
    redn = int(red.sum())
    # 上段：中性灰占比低、黑线像素足够
    if gs >= 40:
        up_grey = float(grey[:gs].mean()) if gs > 0 else 0
        up_dark = int((np.maximum(np.maximum(R, G), B)[:gs] < 90).sum()) if gs > 0 else 0
    else:
        up_grey, up_dark = 0.0, 0
    kind = None
    if gs >= 40 and glen >= 60 and up_grey < 0.35 and up_dark > w * 0.03 \
            and int(red[gs:].sum()) > max(120, w * 0.04):
        kind = "A"
    elif gs < 40 and glen >= h * 0.7 and float(grey.mean()) > 0.5 \
            and redn > max(200, w * h * 0.002):
        kind = "B"
    return kind, gs, glen, redn, w, h, round(up_grey, 3), up_dark


hits = []
for p in glob.glob(r"data/_q7_hits_*.jsonl"):
    with open(p, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                hits.append(json.loads(line))

out = []
drop = {}
for x in hits:
    p = os.path.join(r"data\media", str(x["rid"]), x["fn"])
    if not os.path.exists(p):
        continue
    try:
        kind, gs, glen, redn, w, h, upg, upd = classify(p)
    except Exception:
        continue
    if kind:
        out.append(dict(qid=x["qid"], rid=x["rid"], fn=x["fn"], kind=kind, cut=gs,
                        w=w, h=h, red=redn, upgrey=upg, updark=upd))
    else:
        drop.setdefault(x["kind"], []).append(dict(qid=x["qid"], rid=x["rid"], fn=x["fn"],
                                                    oldkind=x["kind"], gs=gs, glen=glen,
                                                    red=redn, w=w, h=h, upgrey=upg, updark=upd))

with open(r"data/_q7_reclass.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False)
with open(r"data/_q7_reclass_drop.json", "w", encoding="utf-8") as f:
    json.dump(drop, f, ensure_ascii=False, indent=1)

print("旧命中 %d，收紧后保留 %d，剔除 %d" % (len(hits), len(out), sum(len(v) for v in drop.values())))
print("保留：A %d 图 / B %d 图" % (sum(1 for x in out if x["kind"] == "A"),
                                sum(1 for x in out if x["kind"] == "B")))
print("剔除明细：", {k: len(v) for k, v in drop.items()})
