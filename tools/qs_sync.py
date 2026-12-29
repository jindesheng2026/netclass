# -*- coding: utf-8 -*-
"""qs_sync.py —— 把 quality_flags 的「出池」标记同步到 questions.pickable

组卷只认 pickable=1（2.6 万候选从 3.4 秒降到 0.3 秒级），所以台账和组卷之间的桥
就是这一步：**quality_flags 是事实源，pickable 是派生值**。入库时 quality_gate /
origcheck 已经当场同步，这个脚本只负责存量。

用法：
  python tools\\qs_sync.py --dry        # 只看会动多少题，不写库
  python tools\\qs_sync.py --apply      # 出池（原值先存 _pick_bak，可整体回滚）
  python tools\\qs_sync.py --restore    # 按 _pick_bak 还原
"""
import argparse
import os
import sqlite3
import sys
import time

DB = r'E:\jin\netclass\data\app.db'


def conn():
    c = sqlite3.connect(DB, timeout=180)
    c.row_factory = sqlite3.Row
    c.execute('PRAGMA busy_timeout=180000')
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--restore', action='store_true')
    a = ap.parse_args()
    c = conn()

    if a.restore:
        n = c.execute('SELECT COUNT(*) FROM _pick_bak').fetchone()[0]
        c.execute('UPDATE questions SET pickable=(SELECT pickable FROM _pick_bak WHERE _pick_bak.id=questions.id) '
                  'WHERE id IN (SELECT id FROM _pick_bak)')
        c.commit()
        print('已按 _pick_bak 还原 %d 题（备份表保留，确认无误后可 DROP）' % n)
        return

    rows = c.execute("""SELECT f.flag, COUNT(*) n FROM quality_flags f
                        JOIN questions q ON q.id=f.qid
                        WHERE f.active=1 AND f.sev=1 AND q.pickable=1
                        GROUP BY f.flag ORDER BY n DESC""").fetchall()
    total = sum(r['n'] for r in rows)
    print('待出池 %d 题：' % total)
    for r in rows:
        print('  %-20s %6d' % (r['flag'], r['n']))

    if a.dry or not a.apply:
        print('\n（干跑，未写库。确认后加 --apply）')
        return

    c.execute('CREATE TABLE IF NOT EXISTS _pick_bak(id INTEGER PRIMARY KEY, pickable INTEGER, ts TEXT)')
    ts = time.strftime('%Y-%m-%d %H:%M:%S')
    # 只备份「还没备份过」的题，避免二次运行覆盖掉真正的原值
    c.execute("""INSERT OR IGNORE INTO _pick_bak(id, pickable, ts)
                 SELECT q.id, q.pickable, ? FROM quality_flags f
                 JOIN questions q ON q.id=f.qid
                 WHERE f.active=1 AND f.sev=1 AND q.pickable=1""", (ts,))
    c.execute("""UPDATE questions SET pickable=0
                 WHERE id IN (SELECT q.id FROM quality_flags f JOIN questions q ON q.id=f.qid
                              WHERE f.active=1 AND f.sev=1 AND q.pickable=1)""")
    c.commit()
    n_pool = c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
    print('\n已出池 %d 题；组卷池现存 %d 题。回滚：python tools\\qs_sync.py --restore' % (total, n_pool))
    c.close()


if __name__ == '__main__':
    main()
