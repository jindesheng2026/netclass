# -*- coding: utf-8 -*-
"""按流水恢复卡密：读 data/卡密流水.csv，把库里已经没有的码补回去。

用法：
    python tools/restore_codes.py            # 只看会补哪些，不动库
    python tools/restore_codes.py --apply    # 真的写回数据库

只做「补」不做「删」：库里已有的码一律跳过，状态、已用次数都不动。
"""
import os
import re
import sys
import csv
import sqlite3
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'data', 'app.db')
LOG = os.path.join(ROOT, 'data', '卡密流水.csv')


def key(s):
    return re.sub(r'[^0-9A-Z]', '', (s or '').upper())


def main():
    apply = '--apply' in sys.argv
    if not os.path.exists(LOG):
        print('没有流水文件：%s' % LOG)
        return
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.execute('''CREATE TABLE IF NOT EXISTS redeem_codes(
        id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE NOT NULL, code_key TEXT,
        barcode TEXT, grade TEXT DEFAULT '', quota INTEGER DEFAULT 1, used INTEGER DEFAULT 0,
        status TEXT DEFAULT 'unused', batch TEXT DEFAULT '', note TEXT DEFAULT '',
        created_at TEXT NOT NULL, used_at TEXT, last_ip TEXT)''')
    have = set()
    for r in con.execute('SELECT code_key, code FROM redeem_codes'):
        have.add(key(r['code_key'] or r['code']))

    todo, seen = [], set()
    with open(LOG, encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            code = (row.get('卡券码') or '').strip()
            k = key(code)
            if not k or k in have or k in seen:
                continue
            seen.add(k)
            todo.append((code, k, (row.get('条形码') or '').strip(),
                         (row.get('绑定年级') or '').strip(),
                         int(row.get('可生成套数') or 1),
                         (row.get('批次') or ''), (row.get('记录时间') or '')))

    print('库里 %d 个码，流水里能补回 %d 个' % (len(have), len(todo)))
    for c, _k, _b, _g, _q, _ba, _t in todo[:10]:
        print('  + %s  (%s)' % (c, _t))
    if not todo:
        return
    if not apply:
        print('\n这是预演。确认无误后加 --apply 执行：')
        print('  python tools/restore_codes.py --apply')
        return
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    for code, k, bar, grade, quota, batch, _t in todo:
        con.execute('''INSERT OR IGNORE INTO redeem_codes
                       (code,code_key,barcode,grade,quota,status,batch,note,created_at)
                       VALUES(?,?,?,?,?,'unused',?,'按流水恢复',?)''',
                    (code, k, bar or None, grade if grade != '不限' else '', quota, batch, now))
    con.commit()
    print('已补回 %d 个，状态为未用。' % len(todo))


if __name__ == '__main__':
    main()
