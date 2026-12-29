# -*- coding: utf-8 -*-
"""在题库图库里找与给定图片内容相同的副本（缩放/重新压缩过也能认出来）。

两级预筛，避免对几十万张小图做解码：
1. 文件大小 >150KB、宽 >800、高 >400、宽高比 1.15–2.6（只读文件头，不解码）；
2. 候选再判彩色占比（广告图是彩色，题库绝大多数是黑白扫描）；
3. 对彩色候选算 8×8 平均哈希，距离 ≤12 视为同图。

用法：python tools/find_image.py <参考图路径> [--thr 12]
"""
import json
import os
import sys

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = 'data/media'


def ahash(im):
    g = im.convert('L').resize((8, 8), Image.BILINEAR)
    px = list(g.getdata())
    avg = sum(px) / 64.0
    v = 0
    for p in px:
        v = (v << 1) | (1 if p > avg else 0)
    return v


def dist(a, b):
    return bin(a ^ b).count('1')


def colored(im):
    rgb = im.convert('RGB').resize((40, 40))
    px = rgb.tobytes()
    n = 0
    for i in range(0, len(px), 3):
        if max(px[i:i + 3]) - min(px[i:i + 3]) > 45:
            n += 1
    return n / 1600.0


def main():
    src = sys.argv[1]
    thr = int(sys.argv[sys.argv.index('--thr') + 1]) if '--thr' in sys.argv else 12
    # 宽高比区间可调：横版推广图 1.15–2.6，竖版（A4 整页）要往下放到 0.5
    ar_lo, ar_hi = 1.15, 2.6
    if '--ar' in sys.argv:
        ar_lo, ar_hi = [float(x) for x in sys.argv[sys.argv.index('--ar') + 1].split('-')]
    min_kb = 150
    if '--min-kb' in sys.argv:
        min_kb = int(sys.argv[sys.argv.index('--min-kb') + 1])
    ref = Image.open(src)
    a0 = ahash(ref)
    sw, sh = ref.size
    print('参考图 %dx%d aHash %s' % (sw, sh, hex(a0)), flush=True)

    cand = []
    total = 0
    for d, _, fs in os.walk(ROOT):
        if os.path.basename(d) == '_orig':
            continue
        for f in fs:
            if not f.lower().endswith(('.png', '.jpg', '.jpeg')):
                continue
            p = os.path.join(d, f)
            try:
                sz = os.path.getsize(p)
            except OSError:
                continue
            total += 1
            if sz < min_kb * 1000:
                continue
            try:
                with Image.open(p) as im:
                    w, h = im.size
            except Exception:
                continue
            if w < 800 or h < 400:
                continue
            r = float(w) / h
            if not (ar_lo <= r <= ar_hi):
                continue
            cand.append((p, w, h, sz))
    print('扫过 %d 张，尺寸/体积预筛后 %d 张' % (total, len(cand)), flush=True)

    hits = []
    colored_n = 0
    for i, (p, w, h, sz) in enumerate(cand, 1):
        try:
            im = Image.open(p)
            c = colored(im)
        except Exception:
            continue
        if c < 0.06:
            continue
        colored_n += 1
        try:
            dd = dist(a0, ahash(im))
        except Exception:
            continue
        if dd <= thr:
            hits.append({'dist': dd, 'path': p, 'size': [w, h], 'color': round(c, 3)})
        if i % 500 == 0:
            print('  进度 %d/%d，彩色 %d，命中 %d' % (i, len(cand), colored_n, len(hits)), flush=True)
    hits.sort(key=lambda x: x['dist'])
    print('彩色候选 %d，命中 %d' % (colored_n, len(hits)), flush=True)
    for x in hits[:30]:
        print(x, flush=True)
    json.dump(hits, open('data/_findimg_hits.json', 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__':
    main()
