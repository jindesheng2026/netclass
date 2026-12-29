# -*- coding: utf-8 -*-
"""裁边 v2：多进程 + getbbox + 硬链接备份 + 只处理被引用的图。

相比 v1（tools/trim_images.py）的四处改动：
  1. bbox 不再用 Python 双重循环逐像素，改 PIL 的 point+getbbox（C 实现），实测 4 倍；
  2. 多进程（默认 10 个），i7-13650HX 有 14 核 20 线程，v1 只用了一个核；
  3. 备份用硬链接（os.link，几乎零耗时零空间），写盘用「存 tmp → os.replace」，
     保证硬链接仍指向旧内容，不会被覆盖破坏；
  4. 默认只处理 _refimgs.json 里被题目引用的图（196 万），孤儿图（约 120 万）不裁——
     裁了也没人看。

判据改成「空白面积占比 > --min-blank（默认 0.25）才裁」，比 v1 的「任一方向不足 65%」更保守，
裁得少、写盘少、速度快。

用法：
    python tools/trim_images2.py --dry --limit 20000     # 试跑，不写盘
    python tools/trim_images2.py                          # 全量，自动跳过已裁过的
    python tools/trim_images2.py --all --workers 12       # 连孤儿图一起，12 进程
    python tools/trim_images2.py --min-blank 0.15         # 只留 15%
产出：data/图片裁边_清单2.csv、data/_trim2_done.jsonl（分片完成记录）
备份：data/media_orig/<卷ID>/<文件名>（与 v1 同一目录，v1 裁过的会按 bak 存在自动跳过）
"""
import csv
import glob
import json
import os
import shutil
import sys
import time
from multiprocessing import Pool

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

MEDIA = 'data/media'
BAK = 'data/media_orig'
DONE = 'data/_trim2_done.jsonl'
CSV_PATH = 'data/图片裁边_清单2.csv'
PAD = 12
MIN_W, MIN_H = 200, 60
MAX_PIX = 60_000_000
SHARD = 4000

# worker 全局参数
_G = {}


def init_worker(min_blank, dry):
    _G['min_blank'] = min_blank
    _G['dry'] = dry
    Image.MAX_IMAGE_PIXELS = None


def work(shard):
    """处理一个分片，返回 (done, skip, err, rows)"""
    mb, dry = _G['min_blank'], _G['dry']
    done = skip = err = 0
    rows = []
    for rel in shard:
        p = os.path.join(MEDIA, rel)
        bak = os.path.join(BAK, rel)
        if os.path.exists(bak):
            skip += 1
            continue
        try:
            im = Image.open(p)
            w, h = im.size
            if w * h > MAX_PIX or w < MIN_W or h < MIN_H:
                skip += 1
                continue
            g = im.convert('L')
            bb = g.point(lambda v: 255 if v < 200 else 0).getbbox()
            if not bb:
                skip += 1
                continue
            x0, y0, x1, y1 = bb
            bw, bh = x1 - x0, y1 - y0
            blank = 1.0 - (bw * bh) / float(w * h)
            if blank < mb:
                skip += 1
                continue
            box = (max(0, x0 - PAD), max(0, y0 - PAD), min(w, x1 + PAD), min(h, y1 + PAD))
            if not dry:
                os.makedirs(os.path.dirname(bak), exist_ok=True)
                if not os.path.exists(bak):
                    try:
                        os.link(p, bak)          # 硬链接：零拷贝
                    except Exception:
                        shutil.copy2(p, bak)
                frm = (im.format or 'PNG').upper()
                c = im.crop(box)
                tmp = p[:-len(os.path.splitext(p)[1])] + '.tmp' + os.path.splitext(p)[1]
                if frm in ('JPEG', 'JPG'):
                    if c.mode not in ('RGB', 'L'):
                        bg = Image.new('RGB', c.size, (255, 255, 255))
                        bg.paste(c, mask=c.split()[-1] if c.mode in ('RGBA', 'LA') else None)
                        c = bg
                    c.save(tmp, format='JPEG', quality=92, optimize=True)
                else:
                    c.save(tmp, format=frm)
                os.replace(tmp, p)               # 原子替换，硬链接仍是旧内容
            done += 1
            rows.append((p, '%dx%d' % (w, h), '%dx%d' % (box[2] - box[0], box[3] - box[1]),
                         '%.0f%%' % (blank * 100)))
        except Exception as e:
            err += 1
            rows.append((p, '', '', 'ERR:%s' % str(e)[:60]))
    return done, skip, err, rows


def file_list(all_files):
    files = [line.rstrip('\n') for line in open('data/_trim_files.txt', encoding='utf-8')]
    if all_files:
        return files
    refs = json.load(open('data/_refimgs.json', encoding='utf-8'))
    keep = set('%d/%s' % (rid, fn) for rid, fn in refs)
    return [f for f in files if f.replace('\\', '/') in keep]


def load_done():
    got = set()
    if os.path.exists(DONE):
        for line in open(DONE, encoding='utf-8'):
            try:
                got.add(json.loads(line)['shard'])
            except Exception:
                pass
    return got


def main():
    dry = '--dry' in sys.argv
    all_files = '--all' in sys.argv
    workers = 10
    if '--workers' in sys.argv:
        workers = int(sys.argv[sys.argv.index('--workers') + 1])
    mb = 0.25
    if '--min-blank' in sys.argv:
        mb = float(sys.argv[sys.argv.index('--min-blank') + 1])
    limit = 0
    if '--limit' in sys.argv:
        limit = int(sys.argv[sys.argv.index('--limit') + 1])

    t0 = time.time()
    files = file_list(all_files)
    print('候选 %d 张（%s），加载用时 %.1f 秒'
          % (len(files), '全部' if all_files else '仅被引用', time.time() - t0), flush=True)
    if limit:
        files = files[:limit]
    shards = [files[i:i + SHARD] for i in range(0, len(files), SHARD)]
    done_shards = set() if dry else load_done()
    todo = [(i, s) for i, s in enumerate(shards) if i not in done_shards]
    print('分片 %d 个，待做 %d 个，%d 进程，%s，min-blank=%.2f'
          % (len(shards), len(todo), workers, 'dry' if dry else 'writing', mb), flush=True)

    fresh = not os.path.exists(CSV_PATH)
    out = open(CSV_PATH, 'a' if not fresh else 'w', encoding='utf-8-sig', newline='')
    w_csv = csv.writer(out)
    if fresh:
        w_csv.writerow(['路径', '原尺寸', '新尺寸', '空白占比'])
    donef = open(DONE, 'a', encoding='utf-8')

    n_done = n_skip = n_err = 0
    t1 = time.time()
    with Pool(workers, initializer=init_worker, initargs=(mb, dry)) as pool:
        for k, (idx, (done, skip, err, rows)) in enumerate(
                zip([t[0] for t in todo], pool.imap(work, [t[1] for t in todo]))):
            n_done += done
            n_skip += skip
            n_err += err
            for r in rows:
                w_csv.writerow(r)
            out.flush()
            if not dry:
                donef.write(json.dumps({'shard': idx, 'done': done, 't': time.strftime('%H:%M:%S')}) + '\n')
                donef.flush()
            if k % 5 == 0:
                el = time.time() - t1
                speed = n_done / el if el > 0 else 0
                left = sum(len(s) for _, s in todo[k + 1:])
                print('  分片 %d/%d｜已裁 %d｜跳过 %d｜出错 %d｜%.0f 张/分｜剩 %.0f 分钟'
                      % (k + 1, len(todo), n_done, n_skip, n_err, speed * 60,
                         left / speed / 60 if speed else 0), flush=True)
    out.close()
    donef.close()
    el = time.time() - t1
    print('%s：裁边 %d，跳过 %d，出错 %d，%.1f 分钟'
          % ('dry' if dry else 'done', n_done, n_skip, n_err, el / 60), flush=True)


if __name__ == '__main__':
    main()
