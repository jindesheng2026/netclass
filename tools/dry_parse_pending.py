# -*- coding: utf-8 -*-
"""试解析（不写库、不落图）：pending 的初中数学卷跑一遍切题，看能不能出题、有没有答案。
判据用解析器自己的结果，比关键词猜准。
用法：python tools/dry_parse_pending.py [sample 30] [-w 10]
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
        import textkit
        import parser
        lines, _ = textkit.extract_text_lines(path, None, 'x')
        text_len = sum(len(x) for x in lines)
        if text_len < 150:
            return (rid, name, ext, 'scanned', 0, 0, text_len)
        qs = parser.parse_lines(lines)
        n = len(qs)
        na = sum(1 for q in qs if str(q.get('answer') or '').strip())
        return (rid, name, ext, 'ok' if n else 'zero', n, na, text_len)
    except Exception as e:
        return (rid, name, ext, 'err:%s' % str(e)[:40], 0, 0, 0)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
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
            if x[0] in keep and x[2] in ('.pdf', '.docx')]
    c.close()
    if mode == 'sample':
        step = max(1, len(rows) // 40)
        rows = rows[::step][:40]
    print('试解析 %d 卷' % len(rows), flush=True)

    t0 = time.time()
    out = []
    with ProcessPoolExecutor(max_workers=w) as ex:
        for i, r in enumerate(ex.map(work, rows, chunksize=4), 1):
            out.append(r)
            if i % 100 == 0 or i == len(rows):
                print('  %d/%d  %.1f 分钟' % (i, len(rows), (time.time() - t0) / 60), flush=True)

    fp = 'data/未解析_试解析_%s.csv' % ('sample' if mode == 'sample' else 'all')
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['id', 'name', 'ext', 'state', 'nq', 'nans', 'textlen'])
        for r in out:
            wr.writerow(r)
    print('写出', fp, '耗时 %.1f 分钟' % ((time.time() - t0) / 60))

    from collections import Counter
    ok = [r for r in out if r[3] == 'ok']
    print('\n== 状态 ==')
    for k, v in Counter(r[3].split(':')[0] for r in out).most_common():
        print('   %-8s %5d 卷' % (k, v))
    print('\n== 能出题的卷按答案覆盖分档 ==')
    b1 = [r for r in ok if r[5] / max(1, r[4]) >= 0.8]
    b2 = [r for r in ok if 0 < r[5] / max(1, r[4]) < 0.8]
    b3 = [r for r in ok if r[5] == 0]
    print('   答案覆盖≥80%%: %d 卷，共 %d 题' % (len(b1), sum(r[5] for r in b1)))
    print('   部分有答案  : %d 卷，共 %d 题（%d 题带答案）' % (len(b2), sum(r[4] for r in b2), sum(r[5] for r in b2)))
    print('   完全无答案  : %d 卷，共 %d 题' % (len(b3), sum(r[4] for r in b3)))
    print('\n== 题数多的前 8 卷 ==')
    for r in sorted(ok, key=lambda z: -z[4])[:8]:
        print('   #%-6s %3d题/%3d答案  %s' % (r[0], r[4], r[5], r[1][:44]))


if __name__ == '__main__':
    main()
