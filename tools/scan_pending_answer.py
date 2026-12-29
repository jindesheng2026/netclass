# -*- coding: utf-8 -*-
"""预筛：pending（0 题、从未跑过解析）的初中数学卷，判断卷面到底有没有答案/解析。
只抽文本、不落图、不写库，输出 CSV 供人工定档。
用法：
    python tools/scan_pending_answer.py sample 30      # 抽 30 卷校准判据
    python tools/scan_pending_answer.py run -w 8       # 全量
"""
import os
import re
import sys
import csv
import time
import sqlite3
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, '.')
sys.path.insert(0, os.path.join(ROOT, 'tools'))

W = "stage='初中' and subject='数学' and coalesce(question_count,0)=0"

# 卷面答案区的标题类标志
STRONG = re.compile(r'参考答案|答案与解析|答案及解析|参考答案与试题解析|试题解析|【答案】|答案：|答案:')
WEAK = re.compile(r'答案')
# 密集短答案行：1．C  2．A  3．B
DENSE = re.compile(r'\d{1,3}\s*[．.、]\s*(?:[A-D]|对|错|√|×)(?:\s|$)')


def judge(text):
    """返回 (档位, 强信号数, 密集答案数, 证据片段)"""
    if not text or len(text.strip()) < 200:
        return 'X抽取失败', 0, 0, ''
    n = len(text)
    tail = text[int(n * 0.55):]
    strong = STRONG.findall(text)
    strong_tail = STRONG.findall(tail)
    dense = DENSE.findall(text)
    weak = WEAK.findall(text)

    # 每题后跟【答案】的解析版，强信号会出现很多次
    if len(strong) >= 3 or (strong_tail and len(strong) >= 1):
        m = STRONG.search(tail) or STRONG.search(text)
        pos = m.start() if m else 0
        ev = (tail[pos:pos + 80] if m and pos < len(tail) else text[max(0, pos - 100):pos + 80])
        return 'A有答案', len(strong), len(dense), ev.replace('\n', ' / ').strip()
    if dense and len(dense) >= 3:
        m = DENSE.search(text)
        return 'B疑似有答案', len(strong), len(dense), text[max(0, m.start() - 60):m.start() + 60].replace('\n', ' / ').strip()
    if weak and len(weak) >= 3:
        m = WEAK.search(text)
        return 'B疑似有答案', len(strong), len(dense), text[max(0, m.start() - 60):m.start() + 60].replace('\n', ' / ').strip()
    return 'C无答案', len(strong), len(dense), text[-80:].replace('\n', ' / ').strip()


def work(item):
    rid, path, ext, name = item
    try:
        import textkit
        lines, _ = textkit.extract_text_lines(path, None, 'x')
        text = '\n'.join(lines)
        v, s, d, ev = judge(text)
        return (rid, name, ext, v, s, d, len(text), ev)
    except Exception as e:
        return (rid, name, ext, 'X抽取失败', 0, 0, 0, str(e)[:80])


def load(limit=None):
    c = sqlite3.connect('data/app.db')
    rows = c.execute("SELECT id, path, lower(ext), name FROM resources WHERE " + W +
                     " ORDER BY stage, grade, id").fetchall()
    c.close()
    if limit:
        step = max(1, len(rows) // limit)
        rows = rows[::step][:limit]
    return rows


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'sample'
    n = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 30
    w = 8
    if '-w' in sys.argv:
        w = int(sys.argv[sys.argv.index('-w') + 1])

    rows = load(n if mode == 'sample' else None)
    todo = [r for r in rows if r[2] in ('.pdf', '.docx')]
    skip = [r for r in rows if r[2] not in ('.pdf', '.docx')]
    print('待判 %d 卷（pdf/docx），另 %d 卷非 pdf/docx 先跳过' % (len(todo), len(skip)), flush=True)

    t0 = time.time()
    out = []
    with ProcessPoolExecutor(max_workers=w) as ex:
        for i, res in enumerate(ex.map(work, todo, chunksize=4), 1):
            out.append(res)
            if i % 20 == 0 or i == len(todo):
                print('  %d/%d  %.1fs' % (i, len(todo), time.time() - t0), flush=True)

    tag = 'sample' if mode == 'sample' else 'all'
    fp = 'data/未解析_答案预筛_%s.csv' % tag
    with open(fp, 'w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['id', 'name', 'ext', 'verdict', 'strong', 'dense', 'textlen', 'evidence'])
        for r in out:
            wr.writerow(r)
    print('写出', fp, '耗时 %.1f 分钟' % ((time.time() - t0) / 60))

    from collections import Counter
    cnt = Counter(r[3] for r in out)
    print('\n== 判档分布 ==')
    for k, v in cnt.most_common():
        print('   %-12s %5d' % (k, v))

    if mode == 'sample':
        print('\n== 证据抽样 ==')
        for r in out[:12]:
            print('-' * 70)
            print('#%s [%s] %s' % (r[0], r[3], r[1][:44]))
            print('   强%d 密%d 字数%d  %s' % (r[4], r[5], r[6], r[7][:150]))


if __name__ == '__main__':
    main()
