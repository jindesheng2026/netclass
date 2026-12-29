# -*- coding: utf-8 -*-
"""普查：pending（0 题）的初中数学卷，到底有没有文字层。
PDF 用 pymupdf 抽前 3 页 + 末 2 页文字（不开 pdfplumber，秒级）；
docx 用 textkit 抽正文。只判有无文字层，不做答案判断。
用法：python tools/scan_pending_text.py [-w 10]
"""
import os
import sys
import csv
import time
import sqlite3
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, '.')

W = "stage='初中' and subject='数学' and coalesce(question_count,0)=0"


def work(item):
    rid, path, ext, name = item
    try:
        if ext == '.pdf':
            import pymupdf
            d = pymupdf.open(path)
            n = d.page_count
            idx = list(range(min(3, n)))
            if n > 5:
                idx += list(range(n - 2, n))
            txt = ''.join(d[i].get_text() for i in idx)
            d.close()
            chars = len(txt.strip())
            kind = '扫描版无文字' if chars < 50 else ('文字很少' if chars < 400 else '有文字层')
            return (rid, name, ext, n, chars, kind)
        if ext == '.docx':
            import textkit
            lines, _ = textkit.extract_text_lines(path, None, 'x')
            chars = len('\n'.join(lines).strip())
            kind = '扫描版无文字' if chars < 50 else ('文字很少' if chars < 400 else '有文字层')
            return (rid, name, ext, 0, chars, kind)
        return (rid, name, ext, 0, -1, '其他格式')
    except Exception as e:
        return (rid, name, ext, 0, -2, '打开失败:%s' % str(e)[:40])


def main():
    w = 10
    if '-w' in sys.argv:
        w = int(sys.argv[sys.argv.index('-w') + 1])
    c = sqlite3.connect('data/app.db')
    rows = c.execute("SELECT id, path, lower(ext), name FROM resources WHERE " + W + " ORDER BY id").fetchall()
    c.close()
    print('共 %d 卷' % len(rows), flush=True)

    t0 = time.time()
    out = []
    with ProcessPoolExecutor(max_workers=w) as ex:
        for i, r in enumerate(ex.map(work, rows, chunksize=8), 1):
            out.append(r)
            if i % 200 == 0 or i == len(rows):
                print('  %d/%d  %.1f 分钟' % (i, len(rows), (time.time() - t0) / 60), flush=True)

    fp = 'data/未解析_文字层普查.csv'
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['id', 'name', 'ext', 'pages', 'chars', 'kind'])
        for r in out:
            wr.writerow(r)
    print('写出', fp, '耗时 %.1f 分钟' % ((time.time() - t0) / 60))

    from collections import Counter
    print('\n== 按类型 × 格式 ==')
    r2 = Counter((x[2], x[5]) for x in out)
    for (e, k), v in sorted(r2.items(), key=lambda z: -z[1]):
        print('   %-7s %-14s %5d' % (e, k, v))
    print('\n== 汇总 ==')
    for k, v in Counter(x[5] for x in out).most_common():
        print('   %-16s %5d 卷' % (k, v))


if __name__ == '__main__':
    main()
