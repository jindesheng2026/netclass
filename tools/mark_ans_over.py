# -*- coding: utf-8 -*-
"""标记「答案字母超出选项数」的选择题。

症状：答案是 D，但 options 只有 3 项（原卷第 4 项在解析时被吞进第 3 项）。
学生面对这题永远没有正确选项可点，做对也判错。统一打 opts_bad=1 移出组卷池，
不删题、不改答案、不动选项原文，随时可 --undo。

用法：
    python tools/mark_ans_over.py          # 预演，只打印
    python tools/mark_ans_over.py --run    # 真正写库（自动留档）
    python tools/mark_ans_over.py --undo   # 按留档还原
"""
import os
import sys
import csv
import json
import sqlite3
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
ARCH = os.path.join(ROOT, 'data', '_标坏_答案超选项_留档.csv')


def scan(con):
    rows = con.execute("""SELECT id, resource_id, answer, options, opts_bad, pickable
                          FROM questions
                          WHERE qtype='choice' AND has_answer=1
                            AND options LIKE '[%' AND length(trim(answer))=1""").fetchall()
    hits = []
    for r in rows:
        try:
            ol = json.loads(r['options'])
        except Exception:
            continue
        if not isinstance(ol, list) or not ol:
            continue
        a = (r['answer'] or '').strip().upper()
        if 'A' <= a <= 'E' and ord(a) - 64 > len(ol):
            hits.append((r['id'], r['resource_id'], a, len(ol), r['opts_bad'], r['pickable'],
                         str(ol[-1])[:120] if ol else ''))
    return hits


def main():
    run = '--run' in sys.argv
    undo = '--undo' in sys.argv
    con = sqlite3.connect(DB, timeout=120)
    con.row_factory = sqlite3.Row

    if undo:
        if not os.path.exists(ARCH):
            print('没有留档，无法还原：%s' % ARCH)
            return
        n = 0
        with open(ARCH, encoding='utf-8-sig') as f:
            for row in csv.DictReader(f):
                con.execute('UPDATE questions SET opts_bad=? WHERE id=?',
                            (int(row['原opts_bad'] or 0), int(row['id'])))
                n += 1
        con.commit()
        print('已还原 %d 道题的 opts_bad（pickable 请重跑 build_pickable.py）' % n)
        return

    hits = scan(con)
    print('命中 %d 道（全库）' % len(hits))
    todo = [h for h in hits if not h[4]]
    print('  其中 opts_bad 仍为 0 的：%d' % len(todo))
    for h in todo[:10]:
        print('  #%d rid=%s ans=%s 选项=%d | 末项: %s' % (h[0], h[1], h[2], h[3], h[6][:60]))

    if not run:
        print('\n预演结束。执行请加 --run（会先留档到 data/_标坏_答案超选项_留档.csv）')
        return
    if not todo:
        print('无需写库')
        return

    new = not os.path.exists(ARCH)
    with open(ARCH, 'a', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        if new:
            w.writerow(['id', 'resource_id', '答案', '选项数', '原opts_bad', '原pickable', '末项预览', '时间'])
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        for h in todo:
            w.writerow([h[0], h[1], h[2], h[3], h[4], h[5], h[6], now])
    con.executemany('UPDATE questions SET opts_bad=1, pickable=0 WHERE id=?', [(h[0],) for h in todo])
    con.commit()
    print('已标 %d 道 opts_bad=1，留档 -> %s' % (len(todo), ARCH))


if __name__ == '__main__':
    main()
