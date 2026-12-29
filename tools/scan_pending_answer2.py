# -*- coding: utf-8 -*-
"""第二遍：只对「有文字层」的 pending 卷判有没有答案/解析。
文本用 pymupdf 取全文（比 pdfplumber 快一个量级），docx 走 textkit。
用法：python tools/scan_pending_answer2.py [-w 10]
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
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from scan_pending_answer import judge  # 复用判档函数

W = "stage='初中' and subject='数学' and coalesce(question_count,0)=0"


def work(item):
    rid, path, ext, name = item
    try:
        if ext == '.pdf':
            import pymupdf
            d = pymupdf.open(path)
            text = '\n'.join(d[i].get_text() for i in range(d.page_count))
            d.close()
        else:
            import textkit
            lines, _ = textkit.extract_text_lines(path, None, 'x')
            text = '\n'.join(lines)
        v, s, dens, ev = judge(text)
        return (rid, name, ext, v, s, dens, len(text), ev)
    except Exception as e:
        return (rid, name, ext, 'X抽取失败', 0, 0, 0, str(e)[:80])


def main():
    w = 10
    if '-w' in sys.argv:
        w = int(sys.argv[sys.argv.index('-w') + 1])

    keep = set()
    with open('data/未解析_文字层普查.csv', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['kind'] in ('有文字层', '文字很少'):
                keep.add(int(r['id']))
    c = sqlite3.connect('data/app.db')
    rows = [x for x in c.execute("SELECT id, path, lower(ext), name FROM resources WHERE " + W + " ORDER BY id").fetchall()
            if x[0] in keep]
    c.close()
    print('待判 %d 卷' % len(rows), flush=True)

    t0 = time.time()
    out = []
    with ProcessPoolExecutor(max_workers=w) as ex:
        for i, r in enumerate(ex.map(work, rows, chunksize=6), 1):
            out.append(r)
            if i % 100 == 0 or i == len(rows):
                print('  %d/%d  %.1f 分钟' % (i, len(rows), (time.time() - t0) / 60), flush=True)

    fp = 'data/未解析_答案预筛_全部.csv'
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['id', 'name', 'ext', 'verdict', 'strong', 'dense', 'textlen', 'evidence'])
        for r in out:
            wr.writerow(r)
    print('写出', fp, '耗时 %.1f 分钟' % ((time.time() - t0) / 60))

    from collections import Counter
    print('\n== 判档分布 ==')
    for k, v in Counter(r[3] for r in out).most_common():
        print('   %-14s %5d 卷' % (k, v))
    print('\n== 按格式 × 判档 ==')
    for (e, k), v in sorted(Counter((r[2], r[3]) for r in out).items(), key=lambda z: -z[1]):
        print('   %-7s %-14s %5d' % (e, k, v))


if __name__ == '__main__':
    main()
