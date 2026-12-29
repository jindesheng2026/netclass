# -*- coding: utf-8 -*-
"""全库找「纯黑遮挡块」图（原卷用黑色椭圆/方块涂掉数据，抽出后就是一张纯黑图）。

判据：先二值化（灰度 <128 记黑），在 48×48 网格上统计——
  - 黑像素占比 > 0.30（一坨黑块）；
  - 中心 12×12 几乎全黑（>0.90）；
  - 四角 6×6 几乎全白（>0.80）——几何图形的阴影块四角总有线条或色块，会在这里被排除；
  - 黑块只有一个连通区域（>92% 黑像素属于最大连通块）——排除「一堆小方块/文字」被误判。
二值化是为了绕开 JPEG 压缩和缩放产生的灰阶边缘（先前用灰度中间调判据，纯黑椭圆 0.102 的
中间调就被误拦了）。

用法：python tools/find_black_cover.py
产出 data/_black_cover.json
"""
import json
import os
import sys

from PIL import Image

Image.MAX_IMAGE_PIXELS = None
N = 48


def judge(im):
    rgb = im.convert('RGB').resize((N, N), Image.BILINEAR)
    px = list(rgb.getdata())
    # 必须按 RGB 三通道都暗来判「黑」，不能只看灰度 L：
    # 红苹果 / 棕鸟 / 深蓝 T 恤的 L 都低于 128，只看灰度会全判成黑块（实测 61 个命中里 55 个是插画）
    blk = [[1 if (r < 70 and g < 70 and b < 70) else 0
            for (r, g, b) in px[y * N:(y + 1) * N]] for y in range(N)]
    dark = sum(sum(r) for r in blk) / float(N * N)
    c = [blk[y][x] for y in range(18, 30) for x in range(18, 30)]
    center_dark = sum(c) / float(len(c))
    corners = []
    for y0, x0 in ((0, 0), (0, N - 6), (N - 6, 0), (N - 6, N - 6)):
        for y in range(y0, y0 + 6):
            for x in range(x0, x0 + 6):
                corners.append(blk[y][x])
    corner_white = 1.0 - sum(corners) / float(len(corners))

    # 最大连通块占比
    seen = [[0] * N for _ in range(N)]
    best = 0
    for y in range(N):
        for x in range(N):
            if blk[y][x] and not seen[y][x]:
                stack, cnt = [(y, x)], 0
                seen[y][x] = 1
                while stack:
                    cy, cx = stack.pop()
                    cnt += 1
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < N and 0 <= nx < N and blk[ny][nx] and not seen[ny][nx]:
                            seen[ny][nx] = 1
                            stack.append((ny, nx))
                best = max(best, cnt)
    total = sum(sum(r) for r in blk) or 1
    return {'dark': round(dark, 2), 'center': round(center_dark, 2),
            'corner_white': round(corner_white, 2), 'big_blob': round(best / float(total), 2)}


def main():
    pairs = json.load(open('data/_refimgs.json', encoding='utf-8'))
    files = {}
    for rid, fn in pairs:
        files.setdefault(os.path.join('data', 'media', str(rid), fn), str(rid))
    print('去重后被引用的图片 %d 张' % len(files), flush=True)

    hits, checked, i = [], 0, 0
    for p, rid in files.items():
        i += 1
        if i % 20000 == 0:
            print('  已查 %d/%d，命中 %d' % (i, len(files), len(hits)), flush=True)
        try:
            sz = os.path.getsize(p)
        except OSError:
            continue
        if sz > 40000:
            continue
        try:
            with Image.open(p) as im:
                if max(im.size) > 1500:
                    continue
                j = judge(im)
        except Exception:
            continue
        checked += 1
        if (j['dark'] > 0.30 and j['center'] > 0.90 and j['corner_white'] > 0.80
                and j['big_blob'] > 0.92):
            j.update({'path': p, 'rid': rid})
            hits.append(j)
    json.dump(hits, open('data/_black_cover.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('检查 %d 张小图，命中纯黑遮挡块 %d 张' % (checked, len(hits)))
    for h in hits[:10]:
        print(' ', h)


if __name__ == '__main__':
    main()
