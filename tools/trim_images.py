# -*- coding: utf-8 -*-
"""批量裁掉图片四周的大片空白（只裁空白，不动内容）。

背景：PDF/docx 抽图常按整行宽裁，主体只占左边一小块，按像素显示就成了「小图配一条大白带」。
规则 24o。原图备份到 data/media_orig/<卷ID>/<文件名>，出清单 data/图片裁边_清单.csv。

用法：
    python tools/trim_images.py                 # 全量；有进度文件就自动续跑
    python tools/trim_images.py --restart       # 忽略进度，从头扫
    python tools/trim_images.py --limit 5000
    python tools/trim_images.py --dry

续跑机制：文件列表按相对路径排序后编号，每处理 1000 张把 (序号, 相对路径) 写进
data/_trim_progress.json；下次启动按路径二分定位，跳过前面已经扫过的，不再重算 bbox。
"""
import bisect
import csv
import json
import os
import shutil
import sys
import time

from PIL import Image

ROOT = 'data/media'
BAK = 'data/media_orig'
PROG = 'data/_trim_progress.json'
CACHE = 'data/_trim_files.txt'
PAD = 12
RATIO = 0.65      # 墨迹宽/高不足整图这个比例才裁
MIN_W = 200
MIN_H = 60
MAX_PIX = 60_000_000   # 超大全页图（1 亿像素那种）不裁，太吃内存且多半是整页扫描
Image.MAX_IMAGE_PIXELS = None


def bbox(im, step):
    g = im.convert('L')
    w, h = g.size
    px = g.load()
    x0, y0, x1, y1 = w, h, -1, -1
    for y in range(0, h, step):
        for x in range(0, w, step):
            if px[x, y] < 200:
                if x < x0:
                    x0 = x
                if x > x1:
                    x1 = x
                if y < y0:
                    y0 = y
                if y > y1:
                    y1 = y
    return (x0, y0, x1, y1)


def list_files():
    # 316 万个文件名，os.walk 一遍要 1 分钟；缓存到 data/_trim_files.txt，
    # 12 小时内重启直接读缓存（几秒），避免每次续跑都白扫一遍目录
    if os.path.exists(CACHE) and time.time() - os.path.getmtime(CACHE) < 12 * 3600:
        with open(CACHE, encoding='utf-8') as fh:
            return [line.rstrip('\n') for line in fh]
    files = []
    for d, _, fs in os.walk(ROOT):
        if os.path.basename(d) == '_orig':
            continue
        for f in fs:
            if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                files.append(os.path.relpath(os.path.join(d, f), ROOT))
    files.sort()
    with open(CACHE, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(files))
    return files


def load_prog():
    try:
        with open(PROG, encoding='utf-8') as fh:
            return json.load(fh)
    except Exception:
        return {}


def save_prog(index, rel):
    tmp = PROG + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        json.dump({'index': index, 'rel': rel, 'time': time.strftime('%Y-%m-%d %H:%M:%S')}, fh)
    os.replace(tmp, PROG)


def main():
    dry = '--dry' in sys.argv
    limit = None
    if '--limit' in sys.argv:
        limit = int(sys.argv[sys.argv.index('--limit') + 1])
    restart = '--restart' in sys.argv

    os.makedirs(BAK, exist_ok=True)
    csv_path = 'data/图片裁边_清单.csv'
    fresh = not os.path.exists(csv_path)
    out = open(csv_path, 'a' if not fresh else 'w', encoding='utf-8-sig', newline='')
    w_csv = csv.writer(out)
    if fresh:
        w_csv.writerow(['路径', '原尺寸', '新尺寸', '裁掉比例'])

    files = list_files()
    total = len(files)
    start = 0
    if not restart:
        prog = load_prog()
        rel0 = prog.get('rel')
        if rel0:
            i = bisect.bisect_left(files, rel0)
            if i < total and files[i] == rel0:
                start = i + 1
            else:
                start = i
            print('续跑：从第 %d / %d 张之后继续（上次 %s）'
                  % (start, total, prog.get('time', '')), flush=True)
    if restart:
        print('--restart：从头扫，共 %d 张' % total, flush=True)

    n = done = skip = err = 0
    t0 = time.time()
    for idx in range(start, total):
        rel = files[idx]
        n += 1
        if limit and n > limit:
            break
        # 进度放在循环最前面：连续 skip（已裁过的图）时也能推进度，
        # 否则一长段全是 skip 就不落盘，停止后还得重扫这一整段
        if not dry and idx % 5000 == 0:
            save_prog(idx, rel)
        p = os.path.join(ROOT, rel)
        bak = os.path.join(BAK, rel)
        if os.path.exists(bak):
            skip += 1          # 已经裁过，不重复裁
            continue
        try:
            im = Image.open(p)
            w, h = im.size
            if w * h > MAX_PIX:
                skip += 1
                continue
            if w < MIN_W or h < MIN_H:
                skip += 1
                continue
            step = max(1, min(w, h) // 300)
            x0, y0, x1, y1 = bbox(im, step)
            if x1 < 0:
                skip += 1
                continue
            bw, bh = x1 - x0 + 1, y1 - y0 + 1
            if bw / float(w) >= RATIO and bh / float(h) >= RATIO:
                skip += 1
                continue
            box = (max(0, x0 - PAD), max(0, y0 - PAD), min(w, x1 + PAD), min(h, y1 + PAD))
            if not dry:
                os.makedirs(os.path.dirname(bak), exist_ok=True)
                if not os.path.exists(bak):
                    shutil.copy2(p, bak)
                im.crop(box).save(p)
        except Exception as e:
            # 截断图、坏文件、超大图都只记一笔继续，不许整批崩掉
            err += 1
            print('  出错 %s: %s' % (rel, str(e)[:80]), flush=True)
            continue
        done += 1
        w_csv.writerow([p, '%dx%d' % (w, h), '%dx%d' % (box[2] - box[0], box[3] - box[1]),
                        '%.0f%%' % (100 - 100.0 * bw / w)])
        if done % 1000 == 0:
            out.flush()
            print('  已裁 %d，扫过 %d，出错 %d，%.0f 秒' % (done, n, err, time.time() - t0), flush=True)
    out.close()
    if not dry:
        save_prog(min(idx, total - 1), files[min(idx, total - 1)])
    print('%s：扫过 %d 张，裁边 %d，跳过 %d，出错 %d，%.0f 秒'
          % ('dry' if dry else 'done', n, done, skip, err, time.time() - t0))


if __name__ == '__main__':
    main()
