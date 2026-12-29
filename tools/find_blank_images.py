# -*- coding: utf-8 -*-
"""全库找「空白引用图」——word 公式对象（MathType/wmf）渲染失败时只剩一张纯白图，
挂到题干上就是一个看不见的空白块，把版面撑开（`#1231636`「题干图片不匹配」就是这么来的：
p8549_042.png 288×448 全白，真正的算式在 p8549_043.png）。

判据：合成白底后灰度缩到 120px 内，最暗像素 > 245 判纯白；整张 >=230 的极淡图单独记一档。

断点续跑（2026-11-30 补）：
    - 被引用图片路径排序后编号，进度写 data/_blank_progress.json（序号 + 路径 + 时间）
    - 每命中一条立刻追加到 data/_blank_hits.jsonl（崩溃/暂停不丢结果）
    - 结束时汇总成 data/_blank_imgs.json
用法：
    python tools/find_blank_images.py            # 有进度就续跑
    python tools/find_blank_images.py --restart  # 从头扫
"""
import bisect
import json
import os
import sys
import time

from PIL import Image

Image.MAX_IMAGE_PIXELS = None

PROG = 'data/_blank_progress.json'
HITS = 'data/_blank_hits.jsonl'
OUT = 'data/_blank_imgs.json'


def scan(path):
    with Image.open(path) as im:
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA')
            bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
            im = Image.alpha_composite(bg, im)
        g = im.convert('L')
        w, h = g.size
        if w < 20 or h < 20:
            return None, (w, h)
        sc = 120.0 / max(w, h)
        if sc < 1:
            g = g.resize((max(1, int(w * sc)), max(1, int(h * sc))))
        px = list(g.extractdata() if hasattr(g, 'extractdata') else g.getdata())
    mn = min(px)
    mean = sum(px) / float(len(px))
    if mn > 245:
        return 'blank', (w, h, mn, round(mean, 1))
    if mn > 175 and mean > 215:
        return 'faint', (w, h, mn, round(mean, 1))
    return None, (w, h)


def load_hits():
    out, seen = [], set()
    if os.path.exists(HITS):
        with open(HITS, encoding='utf-8') as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    o = json.loads(line)
                except Exception:
                    continue
                if o['path'] in seen:
                    continue
                seen.add(o['path'])
                out.append(o)
    return out, seen


def main():
    restart = '--restart' in sys.argv
    if '--merge' in sys.argv:
        # 只把已有的 _blank_hits.jsonl 合并成 _blank_imgs.json（中断后想立刻看结果时用）
        out, _ = load_hits()
        json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
        blank = [o for o in out if o['kind'] == 'blank']
        print('合并完成：空白 %d 张、极淡 %d 张 → %s' % (len(blank), len(out) - len(blank), OUT), flush=True)
        return
    pairs = json.load(open('data/_refimgs.json', encoding='utf-8'))
    files = {}
    for rid, fn in pairs:
        files.setdefault(os.path.join('data', 'media', str(rid), fn), str(rid))
    paths = sorted(files)
    total = len(paths)
    print('去重后被引用的图片 %d 张' % total, flush=True)

    out, seen = load_hits()
    if out:
        print('已从 %s 读回命中 %d 条' % (HITS, len(out)), flush=True)

    start = 0
    if not restart and os.path.exists(PROG):
        try:
            prog = json.load(open(PROG, encoding='utf-8'))
            rel = prog.get('path')
            if rel:
                i = bisect.bisect_left(paths, rel)
                start = i + 1 if (i < total and paths[i] == rel) else i
                print('续跑：从第 %d / %d 张之后继续（上次 %s）'
                      % (start, total, prog.get('time', '')), flush=True)
        except Exception:
            pass
    if restart:
        print('--restart：从头扫', flush=True)

    fh = open(HITS, 'a', encoding='utf-8')
    n_hit = 0
    t0 = time.time()
    try:
        for i in range(start, total):
            p = paths[i]
            if i % 5000 == 0:
                tmp = PROG + '.tmp'
                json.dump({'index': i, 'path': p, 'time': time.strftime('%Y-%m-%d %H:%M:%S')},
                          open(tmp, 'w', encoding='utf-8'))
                os.replace(tmp, PROG)
            if i % 50000 == 0 and i:
                print('  已查 %d/%d，本轮命中 %d，累计 %d，%.0f 秒'
                      % (i, total, n_hit, len(out), time.time() - t0), flush=True)
            try:
                if os.path.getsize(p) > 800000:
                    continue
            except OSError:
                continue
            try:
                kind, info = scan(p)
            except Exception:
                continue
            if kind and p not in seen:
                o = {'path': p, 'rid': files[p], 'kind': kind, 'info': info}
                out.append(o)
                seen.add(p)
                n_hit += 1
                fh.write(json.dumps(o, ensure_ascii=False) + '\n')
                fh.flush()
    finally:
        fh.close()
        if total:
            json.dump({'index': total - 1, 'path': paths[-1],
                       'time': time.strftime('%Y-%m-%d %H:%M:%S')},
                      open(PROG, 'w', encoding='utf-8'))
        json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
        blank = [o for o in out if o['kind'] == 'blank']
        print('本轮命中 %d，累计空白 %d 张、极淡 %d 张；结果写 %s'
              % (n_hit, len(blank), len(out) - len(blank), OUT), flush=True)


if __name__ == '__main__':
    main()
