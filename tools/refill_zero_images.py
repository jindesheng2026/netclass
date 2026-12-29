# -*- coding: utf-8 -*-
"""回补 0 字节图片：按 textkit._page_figure_rects 重算图块矩形、按页重渲染。

根因：`textkit.extract_pdf` 用 `pix.save(out)` 落盘，矩形退化或越界时写出 0 字节文件；
而落盘前有 `if not os.path.exists(out)`，于是只要文件在（哪怕是 0 字节），
后续任何重解析都不会再生成 → 永久破图。

本工具只做一件事：把 0 字节的同名文件重新渲染出来，非空文件一律不碰。

用法：
    python tools/refill_zero_images.py --dry            # 只报哪些能修
    python tools/refill_zero_images.py --only 13144     # 只修某一卷
    python tools/refill_zero_images.py                  # 修全部（只碰 0 字节文件）
产出：data/零字节图_回补.json
"""
import json
import os
import re
import sys

import pymupdf
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import textkit  # noqa: E402

MEDIA = 'data/media'
RE_ZERO = re.compile(r'_p(\d+)_(\d+)\.png$')


def render(page, rect, out, dpi=300):
    w, h = page.rect.width, page.rect.height
    x0, y0, x1, y1 = rect
    x0, y0 = max(0.0, x0), max(0.0, y0)
    x1, y1 = min(w, x1), min(h, y1)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return 'rect 退化 %.1fx%.1f' % (x1 - x0, y1 - y0)
    pix = page.get_pixmap(clip=pymupdf.Rect(x0, y0, x1, y1), dpi=dpi)
    if pix.width < 2 or pix.height < 2:
        return 'pixmap 空 %dx%d' % (pix.width, pix.height)
    tmp = out + '.tmp.png'
    pix.save(tmp)
    if os.path.getsize(tmp) == 0:
        os.remove(tmp)
        return '落盘 0 字节'
    try:
        with Image.open(tmp) as im:
            im.load()
    except Exception as e:
        os.remove(tmp)
        return 'PNG 打不开 %s' % str(e)[:40]
    os.replace(tmp, out)
    return None


def main():
    dry = '--dry' in sys.argv
    only = None
    if '--only' in sys.argv:
        only = sys.argv[sys.argv.index('--only') + 1]

    zero = json.load(open('data/_zero_imgs.json', encoding='utf-8'))
    by_res = {}
    for z in zero:
        rid, fn = z.split('/', 1)
        m = RE_ZERO.search(fn)
        if not m:
            continue
        by_res.setdefault(rid, []).append((fn, int(m.group(1)), int(m.group(2))))

    import sqlite3
    conn = sqlite3.connect('data/app.db')
    fixed, failed, skipped = [], [], []
    for rid, items in sorted(by_res.items()):
        if only and rid != only:
            continue
        row = conn.execute('select path, ext from resources where id=?', (int(rid),)).fetchone()
        if not row or not os.path.exists(row[0]):
            skipped.append((rid, '源文件不在'))
            continue
        if (row[1] or '').lower() != '.pdf':
            skipped.append((rid, '非 PDF（%s）' % row[1]))
            continue
        doc = pymupdf.open(row[0])
        cache = {}

        def figs_of(pno):
            if pno not in cache:
                pg = doc[pno]
                cache[pno] = textkit._page_figure_rects(pg, pg.rect.width, pg.rect.height)
            return cache[pno]

        for fn, pno, k in items:
            out = os.path.join(MEDIA, rid, fn)
            if os.path.exists(out) and os.path.getsize(out) > 0:
                skipped.append((rid + '/' + fn, '非空'))
                continue
            if pno - 1 >= doc.page_count:
                failed.append((rid + '/' + fn, '超页数'))
                continue
            figs = figs_of(pno - 1)
            if k > len(figs):
                failed.append((rid + '/' + fn, '本页只有 %d 个图块' % len(figs)))
                continue
            if dry:
                fixed.append((rid + '/' + fn, '可修（图块 #%d）' % k))
                continue
            try:
                err = render(doc[pno - 1], figs[k - 1], out)
            except Exception as e:
                err = str(e)[:60]
            if err:
                failed.append((rid + '/' + fn, err))
            else:
                fixed.append((rid + '/' + fn, '%d 字节' % os.path.getsize(out)))
        doc.close()

    print('%s：可修/已修 %d，失败 %d，跳过 %d'
          % ('dry' if dry else 'done', len(fixed), len(failed), len(skipped)), flush=True)
    for k, v in failed[:15]:
        print('  失败', k, v)
    for k, v in skipped[:8]:
        print('  跳过', k, v)
    json.dump({'fixed': fixed, 'failed': failed, 'skipped': skipped},
              open('data/零字节图_回补.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
