# -*- coding: utf-8 -*-
"""D436 第五类：下标 2/3 被抽成上标 2/3（x1，x²；y1，y²，y³；a1，a²，a³）
只处理数学卷、只认 x y a b m n p q k（物理的 v²/R² 是真平方，不动）。
判据（相邻序号对）：L1·sep·L² / L²·sep·L1|2|3 / L2·sep·L³ / L³·sep·L4
处置：把上标改成对应数字（原卷就是下标），修后仍命中 → 出池。
用法：python _e63_fix5.py [--apply]
"""
import json
import os
import re
import sqlite3
import sys

DB = r"E:\jin\netclass\data\app.db"
EXP = r"E:\jin\netclass\data\export"
L = u'[xXyYaAbBmMnNpPqQkK]'
SEP = u'[\\s、,，]{0,3}'
PAT = [
    (re.compile(u'(%s)1%s\\1²' % (L, SEP)), u'²', u'2'),
    (re.compile(u'(%s)²%s\\1[123]' % (L, SEP)), u'²', u'2'),
    (re.compile(u'(%s)2%s\\1³' % (L, SEP)), u'³', u'3'),
    (re.compile(u'(%s)³%s\\1[4]' % (L, SEP)), u'³', u'3'),
]


def fix(stem):
    s, n = stem, 0
    for rx, old, new in PAT:
        while True:
            m = rx.search(s)
            if not m:
                break
            cut = m.start() + m.group(0).index(old, len(m.group(1)))
            s = s[:cut] + new + s[cut + len(old):]
            n += 1
    return s, n


def hit(stem):
    return any(rx.search(stem) for rx, _, _ in PAT)


con = sqlite3.connect(DB)
con.execute('PRAGMA busy_timeout=900000')
rows = con.execute("""SELECT q.id,q.resource_id,q.stem
                      FROM questions q JOIN resources r ON r.id=q.resource_id
                      WHERE q.pickable=1 AND r.subject='数学'""").fetchall()
fixed, dirty = [], []
for id_, rid, st in rows:
    s = st or u''
    if not hit(s):
        continue
    new, n = fix(s)
    if n and not hit(new):
        fixed.append((id_, rid, s, new))
    else:
        dirty.append((id_, rid, s))

print('数学在池 %d ｜ 可修 %d ｜ 修不净 %d' % (len(rows), len(fixed), len(dirty)))
for x in dirty[:10]:
    print('  dirty #%-8d %s' % (x[0], re.sub(r'\\s+', ' ', x[2])[:100]))
print('--- 修复样例')
for x in fixed[:8]:
    print('  #%-8d %s' % (x[0], re.sub(r'\\s+', ' ', x[2])[:100]))
    print('        -> %s' % re.sub(r'\\s+', ' ', x[3])[:100])
json.dump({'fixed': [list(x) for x in fixed], 'dirty': dirty},
          open(os.path.join(EXP, '_d436_fix5.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if '--apply' not in sys.argv:
    print('（dry run，未写库）')
    sys.exit(0)

cur = con.cursor()
cur.execute('DROP TABLE IF EXISTS _d436_r_bak')
cur.execute("CREATE TABLE _d436_r_bak(id INTEGER PRIMARY KEY, resource_id INT, stem_old TEXT, stem_new TEXT)")
cur.executemany('INSERT OR REPLACE INTO _d436_r_bak VALUES(?,?,?,?)', [tuple(x) for x in fixed])
cur.executemany('UPDATE questions SET stem=? WHERE id=?', [(x[3], x[0]) for x in fixed])
before = cur.execute('SELECT COUNT(*) FROM manual_block').fetchone()[0]
for a, b, c in dirty:
    cur.execute('INSERT OR REPLACE INTO manual_block(qid,reason,ts) VALUES(?,?,?)',
                (a, u'D436 上下标混写修不净', '2026-12-15'))
con.commit()
after = cur.execute('SELECT COUNT(*) FROM manual_block').fetchone()[0]
print('已修 %d（备份 _d436_r_bak）｜ 修不净出池 %d ｜ manual_block %d -> %d' % (len(fixed), len(dirty), before, after))
