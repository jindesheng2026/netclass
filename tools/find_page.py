# -*- coding: utf-8 -*-
"""两阶段找「整页宣传图」的同款副本（比 find_image.py 的 8×8 哈希可靠）。

第一阶段只读文件头（不解码）：体积 ≥80KB、宽 ≥700、宽高比落在参考图 ±9% 内；
第二阶段才对入选的少量图解码，算 32×32 彩色逐像素差（mae）+ 16×16 灰度哈希距离。

用法：python tools/find_page.py <参考图>
产出 data/_page_hits.json（按 mae 升序）
"""
import json
import os
import sys

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = 'data/media'


def hash16(im):
    g = im.convert('L').resize((16, 16), Image.BILINEAR)
    px = list(g.getdata())
    avg = sum(px) / 256.0
    v = 0
    for p in px:
        v = (v << 1) | (1 if p > avg else 0)
    return v


def thumb32(im):
    return im.convert('RGB').resize((32, 32), Image.BILINEAR)


def mae(a, b):
    pa, pb = a.tobytes(), b.tobytes()
    return sum(abs(pa[i] - pb[i]) for i in range(len(pa))) / float(len(pa))


def colored(im):
    px = im.convert('RGB').resize((40, 40)).tobytes()
    n = 0
    for i in range(0, len(px), 3):
        if max(px[i:i + 3]) - min(px[i:i + 3]) > 40:
            n += 1
    return n / 1600.0


def main():
    src = sys.argv[1]
    ref = Image.open(src)
    rw, rh = ref.size
    rar = float(rw) / rh
    h0 = hash16(ref)
    t0 = thumb32(ref)
    lo, hi = rar * 0.91, rar * 1.09
    print('参考 %dx%d 比例 %.3f，比例窗口 %.3f–%.3f' % (rw, rh, rar, lo, hi), flush=True)

    cand = []
    n = 0
    files_ = []
    for d, _, fs in os.walk(ROOT):
        if os.path.basename(d) == '_orig':
            continue
        for f in fs:
            if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                files_.append(os.path.join(d, f))
    print('图片文件共 %d 个，先按体积筛（宣传页压缩后也有几百 KB）' % len(files_), flush=True)
    big = 0
    for p in files_:
        try:
            sz = os.path.getsize(p)
        except OSError:
            continue
        if sz < 250000:
            continue
        big += 1
        try:
            with Image.open(p) as im:
                w, h = im.size
        except Exception:
            continue
        n += 1
        r = float(w) / h
        if lo <= r <= hi and w >= 700:
            cand.append((p, w, h))
    print('≥250KB 的 %d 张，读头过筛 %d 张，比例/尺寸入选 %d 张' % (big, n, len(cand)), flush=True)

    rows = []
    for i, (p, w, h) in enumerate(cand, 1):
        try:
            with Image.open(p) as im:
                im.load()
                c = colored(im)
                hh = hash16(im)
                m = mae(t0, thumb32(im))
        except Exception:
            continue
        rows.append({'path': p, 'size': [w, h], 'color': round(c, 3),
                     'hdist': bin(h0 ^ hh).count('1'), 'mae': round(m, 1)})
        if i % 300 == 0:
            print('  解码 %d/%d' % (i, len(cand)), flush=True)
    rows.sort(key=lambda x: x['mae'])
    json.dump(rows, open('data/_page_hits.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('写入 %d 条，最像的 10 张：' % len(rows))
    for x in rows[:10]:
        print(' ', x)


if __name__ == '__main__':
    main()
