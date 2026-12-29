# -*- coding: utf-8 -*-
"""用版面还原器抽取「计算1000题」题目卷与答案卷，按题号配对。
用法：python tools/extract_calc1000.py
输出：data/计算1000题_配对.csv
"""
import os
import re
import sys
import csv
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, '.')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import pdfplumber
from formula_layout import layout_lines

Q_RID, A_RID = 6251, 6019
HEAD = re.compile(r'质心灵动量|eduzhixin|学理科|找质心|^第[一二三四五六七八九十]+部分|^模块[一二三四五六七八九十]|^\d{1,3}$')


def page_rows(path):
    out = []
    with pdfplumber.open(path) as pdf:
        for i, pg in enumerate(pdf.pages, 1):
            for line in layout_lines(pg):
                if HEAD.search(line):
                    continue
                out.append((i, line.strip()))
    return out


def split_q(rows):
    """题目卷：'1、xxx' 起题，无题号的行并入上一题"""
    qs, cur = {}, None
    orphan = []
    for pno, line in rows:
        m = re.match(r'^(\d{1,4})\s*、\s*(.*)$', line)
        if m:
            n = int(m.group(1))
            cur = n
            qs[n] = {'stem': m.group(2).strip(), 'page': pno}
        elif cur is not None:
            qs[cur]['stem'] = (qs[cur]['stem'] + ' ' + line).strip()
        else:
            orphan.append((pno, line))
    return qs, orphan


def split_a(rows):
    """答案卷：'25.原式=...' 起题"""
    ans, cur = {}, None
    orphan = []
    for pno, line in rows:
        m = re.match(r'^(\d{1,4})\s*\.\s*(.*)$', line)
        if m:
            n = int(m.group(1))
            cur = n
            ans[n] = m.group(2).strip()
        elif cur is not None:
            ans[cur] = (ans[cur] + ' ' + line).strip()
        else:
            orphan.append((pno, line))
    return ans, orphan


def main():
    c = sqlite3.connect('data/app.db')
    qpath = c.execute('select path from resources where id=?', (Q_RID,)).fetchone()[0]
    apath = c.execute('select path from resources where id=?', (A_RID,)).fetchone()[0]

    qrows = page_rows(qpath)
    arows = page_rows(apath)
    print('题目卷还原 %d 行，答案卷还原 %d 行' % (len(qrows), len(arows)))

    qs, qo = split_q(qrows)
    ans, ao = split_a(arows)
    print('切出题目 %d 道（1-%s），答案 %d 条（1-%s）' % (
        len(qs), max(qs) if qs else 0, len(ans), max(ans) if ans else 0))
    print('题目卷孤行 %d 条，答案卷孤行 %d 条' % (len(qo), len(ao)))
    for x in qo[:5]:
        print('   孤行 p%d: %s' % x)

    miss_q = [i for i in range(1, 1001) if i not in qs]
    miss_a = [i for i in range(1, 1001) if i not in ans]
    print('缺题目 %d 个: %s' % (len(miss_q), miss_q[:20]))
    print('缺答案 %d 个: %s' % (len(miss_a), miss_a[:20]))

    # 短题干 = 切歪了
    short = [(i, qs[i]['stem']) for i in sorted(qs) if len(qs[i]['stem']) < 4]
    print('题干过短（<4 字）%d 道: %s' % (len(short), short[:8]))

    with open('data/计算1000题_配对.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['seq', 'stem', 'answer', 'q_page'])
        for i in range(1, 1001):
            w.writerow([i, qs.get(i, {}).get('stem', ''), ans.get(i, ''), qs.get(i, {}).get('page', '')])
    print('写出 data/计算1000题_配对.csv')

    print('\n== 开头 8 对 ==')
    for i in range(1, 9):
        print('  %3d. %s' % (i, qs.get(i, {}).get('stem', '')[:70]))
        print('       → %s' % ans.get(i, '')[:70])


if __name__ == '__main__':
    main()
