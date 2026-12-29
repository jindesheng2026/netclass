# -*- coding: utf-8 -*-
"""修「答案残片」：解答题 answer 只剩「（1）」「（2）」这类标号。

策略（按规则 16）：
1. analysis 里有【答案】段的，把答案段取出来回填 answer；
2. 取不到的，清空答案并置 has_answer=0（不参与自动判分），题本身保留在库里；
3. 全部改动写备份 data/_answer_stub_bak.json，出清单 data/答案残片_处理清单.csv。

用法：python tools/fix_answer_stub.py [dry|run]
"""
import csv
import json
import os
import re
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DB_PATH  # noqa: E402

STUB = re.compile(r'^\s*[（(]\s*(\d+)\s*[）)]\s*$')
ANS_BLOCK = re.compile(r'【答案】\s*(.+?)(?=【解析】|【详解】|【分析】|【点睛】|$)', re.S)
NOISE = re.compile(r'【[^】]{1,6}】')


def clean(text):
    t = NOISE.sub('', text or '')
    t = re.sub(r'\s+\n', '\n', t)
    return t.strip(' \t\r\n　:：')


def main(mode='dry'):
    conn = sqlite3.connect(DB_PATH, timeout=60)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""SELECT q.id, q.answer, q.analysis, q.has_answer
                           FROM questions q JOIN resources r ON q.resource_id=r.id
                           WHERE r.dup_of IS NULL AND q.qtype='solve'""").fetchall()
    fixed, dropped, bak, report = [], [], [], []
    for r in rows:
        a = (r['answer'] or '').strip()
        if not STUB.match(a):
            continue
        m = ANS_BLOCK.search(r['analysis'] or '')
        new = clean(m.group(1)) if m else ''
        if len(new) >= 6 and not STUB.match(new):
            fixed.append(r['id'])
            bak.append({'id': r['id'], 'answer': a, 'has_answer': r['has_answer']})
            report.append((r['id'], '从解析回填', new[:60].replace('\n', ' ')))
            if mode == 'run':
                conn.execute('UPDATE questions SET answer=?, has_answer=1 WHERE id=?', (new, r['id']))
        else:
            dropped.append(r['id'])
            bak.append({'id': r['id'], 'answer': a, 'has_answer': r['has_answer']})
            report.append((r['id'], '无法回填→置无答案', ''))
            if mode == 'run':
                conn.execute('UPDATE questions SET has_answer=0 WHERE id=?', (r['id'],))
    if mode == 'run':
        conn.commit()
    conn.close()

    with open(os.path.join(os.path.dirname(DB_PATH), '_answer_stub_bak.json'), 'w', encoding='utf-8') as f:
        json.dump(bak, f, ensure_ascii=False)
    with open(os.path.join(os.path.dirname(DB_PATH), '答案残片_处理清单.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['题ID', '处理', '新答案前60字'])
        w.writerows(report)
    print('%s：残片 %d 道，回填 %d，置无答案 %d' % (mode, len(report), len(fixed), len(dropped)))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'dry')
