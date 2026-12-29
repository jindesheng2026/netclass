"""全量找 logo 条族（不依赖候选集）。

第一步只读图片头取尺寸（不解码），按 (资源,宽,高) 分组；
第二步对组内 >=4 张的再解码，算黑/彩占比与 dHash 一致率，全部合格才判 logo 条。
"""
import os, csv, re, sqlite3, collections, multiprocessing as mp
import numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True

DB = r"E:\jin\netclass\data\app.db"
ROOT = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\logo条族_全量.csv"


def refs():
    c = sqlite3.connect(DB)
    seen, out = set(), []
    for rid, stem in c.execute("SELECT resource_id, stem FROM questions WHERE stem LIKE '%【IMG:%'"):
        for n in re.findall(r"【IMG:([^】]+)】", stem or ""):
            b = re.sub(r"\.(wmf|emf)$", ".png", n, flags=re.I)
            k = (rid, b)
            if k not in seen:
                seen.add(k); out.append(k)
    return out


def size_of(item):
    rid, fn = item
    p = os.path.join(ROOT, str(rid), fn)
    try:
        with Image.open(p) as im:
            return (rid, im.size[0], im.size[1], fn)
    except Exception:
        return None


def profile(args):
    rid, w, h, fn = args
    p = os.path.join(ROOT, str(rid), fn)
    try:
        im = Image.open(p); im.load(); im = im.convert("RGB")
    except Exception:
        return None
    a = np.asarray(im.resize((min(w, 320), max(1, int(h * min(w, 320) / max(1, w))))), dtype=np.int16)
    R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    mx = np.maximum(np.maximum(R, G), B)
    mn = np.minimum(np.minimum(R, G), B)
    black = float(((mx < 110) & ((mx - mn) < 40)).mean())
    col = float(((mx - mn) > 50).mean())
    g = im.convert("L").resize((24, 8), Image.LANCZOS)
    v = np.asarray(g, dtype=np.int16)
    return (rid, w, h, fn, black, col, (v[:, 1:] > v[:, :-1]).reshape(-1))


def main():
    items = refs()
    print("被引用图", len(items), flush=True)
    sz = []
    with mp.Pool(max(4, (os.cpu_count() or 8) - 1)) as pool:
        for i, r in enumerate(pool.imap_unordered(size_of, items, chunksize=500), 1):
            if r:
                sz.append(r)
            if i % 200000 == 0:
                print("取尺寸", i, flush=True)
    g = collections.defaultdict(list)
    for rid, w, h, fn in sz:
        if w / max(1, h) >= 1.8 and w >= 120 and h >= 24 and h <= 420:
            g[(rid, w, h)].append(fn)
    cand = [(k, v) for k, v in g.items() if len(v) >= 4]
    print("尺寸组>=4:", len(cand), "图", sum(len(v) for k, v in cand), flush=True)
    flat = [(k[0], k[1], k[2], fn) for k, v in cand for fn in v]
    prof = collections.defaultdict(list)
    with mp.Pool(max(4, (os.cpu_count() or 8) - 1)) as pool:
        for i, r in enumerate(pool.imap_unordered(profile, flat, chunksize=200), 1):
            if r:
                prof[(r[0], r[1], r[2])].append(r)
    out = []
    for key, items2 in prof.items():
        if len(items2) < 4:
            continue
        ref = items2[0][6]
        same = sum(1 for it in items2 if int((it[6] != ref).sum()) <= 10)
        rate = same / float(len(items2))
        blk = sum(x[4] for x in items2) / len(items2)
        col = sum(x[5] for x in items2) / len(items2)
        if rate < 0.85 or blk > 0.06 or col < 0.05:
            continue
        out.append([key[0], key[1], key[2], len(items2), round(rate, 2),
                    round(blk, 3), round(col, 3), items2[0][3]])
    out.sort(key=lambda x: -x[3])
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "w", "h", "图数", "一致率", "黑占比", "彩占比", "样例"])
        w.writerows(out)
    print("族", len(out), "资源", len({x[0] for x in out}), "图", sum(x[3] for x in out))
    for x in out[:30]:
        print(x)


if __name__ == "__main__":
    main()
