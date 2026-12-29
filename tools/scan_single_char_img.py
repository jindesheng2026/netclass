"""找"被题干引用的单字图"：小尺寸、近似方形、体积很小的图。

这类图是 PDF 里某个字用了异常字体，被当成独立图片切出来的，
在页面上会显示成一个明显大于正文的字（如 #1295203 的"的"）。
"""
import os, sys, json, csv, re, sqlite3, multiprocessing as mp
from PIL import Image

DB = r"E:\jin\netclass\data\app.db"
ROOT = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\单字图_候选.csv"

def refs():
    c = sqlite3.connect(DB)
    m = {}
    for qid, rid, stem in c.execute("SELECT id, resource_id, stem FROM questions WHERE stem LIKE '%【IMG:%'"):
        for name in re.findall(r"【IMG:([^】]+)】", stem or ""):
            base = re.sub(r"\.(wmf|emf)$", ".png", name, flags=re.I)
            m.setdefault((rid, base), []).append(qid)
    return m
def work(item):
    rid, fn, qids = item
    p = os.path.join(ROOT, str(rid), fn)
    try:
        sz = os.path.getsize(p)
        if sz > 60000:
            return None
        im = Image.open(p)
        w, h = im.size
    except Exception:
        return None
    if not (28 <= w <= 260 and 28 <= h <= 260):
        return None
    if not (0.55 <= w / max(h, 1) <= 1.8):
        return None
    return [rid, fn, w, h, sz, ",".join(str(x) for x in qids[:5]), len(qids)]

def main():
    m = refs()
    print("引用图去重（资源,文件名）:", len(m), flush=True)
    items = [(rid, fn, q) for (rid, fn), q in m.items()]
    hits = []
    with mp.Pool(max(4, (os.cpu_count() or 8) - 1)) as pool:
        for i, r in enumerate(pool.imap_unordered(work, items, chunksize=300), 1):
            if r:
                hits.append(r)
            if i % 200000 == 0:
                print("已查 %d，命中 %d" % (i, len(hits)), flush=True)
    print("检查 %d，命中 %d" % (len(items), len(hits)))
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "file", "w", "h", "bytes", "question_ids", "题数"])
        w.writerows(hits)
    print("已写", OUT)

if __name__ == "__main__":
    main()
