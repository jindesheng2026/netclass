# -*- coding: utf-8 -*-
"""按题干指纹找「同一份卷的副本」，把 C 档的处置传导到整组。

分档是按卷做的，同一份教辅常有多份拷贝（学生版/教师版/_2/_3/不同目录），
副本题量少时不会进分档，于是一份被清空解析、另一份还能对外发。

用法：
  python tools/propagate_internal.py          # 只报告
  python tools/propagate_internal.py --write  # 打标
"""
import os
import re
import sys
import hashlib
import sqlite3
from collections import defaultdict

DB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'app.db')


def nz(s):
    return re.sub(r'[\s\u3000（）()【】\[\]，,。．.、；;：:]', '', s or '')


def main():
    write = '--write' in sys.argv
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row

    rows = db.execute('''SELECT resource_id, stem FROM questions
                         WHERE COALESCE(stem,'')<>'' AND length(stem)>=8''').fetchall()
    print('可参与指纹的题：%d' % len(rows))

    # 卷 → 题干 hash 集合
    qs = defaultdict(set)
    for r in rows:
        qs[r['resource_id']].add(hashlib.md5(nz(r['stem'])[:120].encode('utf-8', 'ignore')).hexdigest()[:12])
    # 指纹：前 40 个 hash 排序后拼接（同一份卷不论题序都应撞得上）
    groups = defaultdict(list)
    for rid, hs in qs.items():
        if len(hs) < 5:
            continue
        groups['|'.join(sorted(hs)[:40])].append(rid)

    multi = {k: v for k, v in groups.items() if len(v) > 1}
    print('同指纹卷组：%d 组，涉及 %d 卷' % (len(multi), sum(len(v) for v in multi.values())))

    tier = {r['resource_id']: r['tier'] for r in db.execute('SELECT resource_id,tier FROM copyright_tier')}
    cur = {r['id']: (r['internal_only'] or 0) for r in db.execute('SELECT id,internal_only FROM resources')}
    name = {r['id']: (r['name'] or '') for r in db.execute('SELECT id,name FROM resources')}

    need = []
    for k, rids in multi.items():
        rids = [r for r in rids if r in cur]
        if not rids:
            continue
        # 组内最严档位
        worst = 'A'
        for r in rids:
            t = tier.get(r)
            if t == 'C' or cur.get(r):
                worst = 'C'
            elif t == 'B' and worst != 'C':
                worst = 'B'
        if worst == 'C':
            for r in rids:
                if not cur.get(r):
                    need.append(r)

    print('应补标内部但当前仍公开的卷：%d 份' % len(need))
    shown = 0
    for r in need:
        if shown >= 10:
            break
        print('  %6d %s' % (r, name.get(r, '')[:44]))
        shown += 1

    if write and need:
        now = __import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        db.executemany('UPDATE resources SET internal_only=1 WHERE id=?', [(r,) for r in need])
        db.executemany('''INSERT INTO copyright_tier(resource_id,tier,note)
                          VALUES(?,'C',?)
                          ON CONFLICT(resource_id) DO UPDATE SET tier='C',note=excluded.note''',
                       [(r, '按题干指纹跟随整组标内部 ' + now) for r in need])
        db.commit()
        tot = db.execute('SELECT COUNT(*) FROM resources WHERE COALESCE(internal_only,0)=1').fetchone()[0]
        print('已补标 %d 卷，内部卷合计 %d 份' % (len(need), tot))
    elif need:
        print('\n[干跑] 加 --write 执行补标')
    db.close()


if __name__ == '__main__':
    main()
