# -*- coding: utf-8 -*-
"""全库扫题干图是否含答案区（D240）。多进程，输出 data/_q7_hits.jsonl"""
import os, sys, re, json, sqlite3, time
os.chdir(r"E:\jin\netclass")
from PIL import Image
import numpy as np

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
    glen, gs = 0, 0
    if len(st):
        lens = en - st
        k = int(np.argmax(lens))
        glen, gs = int(lens[k]), int(st[k])
    red = ((a[:, :, 0] > 130) & (a[:, :, 1] < 120) & (a[:, :, 2] < 120))
    redn = int(red.sum())
    kind = None
    if gs >= 40 and glen >= 60 and int(red[gs:].sum()) > max(120, w * 0.04):
        upper_dark = int((mean[:gs] < 110).sum())
        kind = "A" if upper_dark > w * 0.002 else "B"
    elif gs < 40 and glen >= h * 0.7 and redn > max(200, w * h * 0.002):
        kind = "B"
    return kind, gs, glen, redn, w, h


def work(job):
    qid, rid, stem = job
    out = []
    for fn in IMG_RE.findall(stem):
        p = os.path.join(r"data\media", str(rid), fn)
        if not os.path.exists(p):
            continue
        try:
            kind, gs, glen, redn, w, h = classify(p)
        except Exception:
            continue
        if kind:
            out.append({"qid": qid, "rid": rid, "fn": fn, "kind": kind,
                        "cut": gs, "glen": glen, "red": redn, "w": w, "h": h})
    return out


if __name__ == "__main__":
    lo = int(sys.argv[1]); hi = int(sys.argv[2])
    t0 = time.time()
    c = sqlite3.connect(r"data/app.db"); c.row_factory = sqlite3.Row
    rows = c.execute("SELECT id, resource_id, stem FROM questions "
                     "WHERE id>=? AND id<=? AND stem LIKE '%【IMG:%'", (lo, hi)).fetchall()
    jobs = [(r["id"], r["resource_id"], r["stem"]) for r in rows]
    c.close()
    from multiprocessing import Pool
    hits = []
    with Pool(6) as pool:
        for res in pool.imap_unordered(work, jobs, chunksize=200):
            if res:
                hits.extend(res)
    outp = r"data/_q7_hits_%d_%d.jsonl" % (lo, hi)
    with open(outp, "w", encoding="utf-8") as f:
        for h in hits:
            f.write(json.dumps(h, ensure_ascii=False) + "\n")
    print("[%d-%d] 题 %d，命中图 %d，用时 %.0f 秒 -> %s" % (lo, hi, len(jobs), len(hits), time.time() - t0, outp))
