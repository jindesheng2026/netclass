"""按尺寸预筛 + OpenCV 二维码检测，找营销二维码图（只读）。

只对 100-600 边长、近似方形的图做检测（二维码的实际形态），
避免对 366 万张全量跑 cv2。
输出：data/export/二维码图_命中.csv（rid,file,w,h,decoded,path）
"""
import os, csv, sys, time, multiprocessing as mp
from PIL import Image

ROOT = r"E:\jin\netclass\data\media"
OUT = r"E:\jin\netclass\data\export\二维码图_命中.csv"

def files_iter(root):
    for dirpath, _d, files in os.walk(root):
        rid = os.path.basename(dirpath)
        for fn in files:
            if fn.lower().endswith((".png", ".jpg", ".jpeg", ".bmp")):
                yield rid, os.path.join(dirpath, fn), fn

def work(args):
    import cv2
    rid, path, fn = args
    try:
        im = Image.open(path)
        w, h = im.size
    except Exception:
        return None
    if w < 90 or h < 90 or w > 600 or h > 600:
        return None
    if not (0.88 <= w / max(h, 1) <= 1.14):
        return None
    img = cv2.imread(path)
    if img is None:
        return None
    det = cv2.QRCodeDetector()
    try:
        ok, pts = det.detect(img)
    except Exception:
        return None
    if not ok or pts is None:
        return None
    decoded = ""
    try:
        txt, _p, _ = det.detectAndDecode(img)
        decoded = (txt or "").strip()
    except Exception:
        pass
    return [rid, fn, w, h, 1 if decoded else 0, decoded[:80], path]

def main():
    nproc = max(4, (os.cpu_count() or 8) - 1)
    t0 = time.time()
    total = 0
    hits = []
    with mp.Pool(nproc) as pool:
        for r in pool.imap_unordered(work, files_iter(ROOT), chunksize=200):
            total += 1
            if r:
                hits.append(r)
            if total % 200000 == 0:
                print("已扫 %d，命中 %d，%.0fs" % (total, len(hits), time.time() - t0), flush=True)
    print("图片总数 %d，命中 %d，用时 %.0fs" % (total, len(hits), time.time() - t0))
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rid", "file", "w", "h", "decoded", "text", "path"])
        w.writerows(hits)
    print("已写", OUT)
    for h in hits[:10]:
        print("  ", h[0], h[1], h[2], "x", h[3], "decoded=", h[4])

if __name__ == "__main__":
    main()
