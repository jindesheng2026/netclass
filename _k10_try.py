# -*- coding: utf-8 -*-
"""D444 试验：用源 docx 表格重建题干（只打印，不写库）"""
import re
import sqlite3

import docx

con = sqlite3.connect(r"E:\jin\netclass\data\app.db", timeout=900)
con.row_factory = sqlite3.Row
cur = con.cursor()
cur.execute('PRAGMA busy_timeout=900000')
IMG = re.compile(u'【IMG:[^】]*】')


def rebuild(stem, path):
    try:
        d = docx.Document(path)
    except Exception as e:
        return None, 'open失败 %s' % e
    if '|' not in stem:
        return None, '无竖线'
    tables = []
    for t in d.tables:
        rows = [[c.text.strip() for c in r.cells] for r in t.rows]
        if rows and all(len(r) == len(rows[0]) for r in rows):
            tables.append(rows)
    first_pipe = stem.index('|')
    last_pipe = stem.rindex('|')
    before = stem[:first_pipe].rstrip()
    after = stem[last_pipe + 1:].lstrip()
    best = None
    for rows in tables:
        # 表头首格须出现在 before 尾部，次格须出现在 stem 中
        c0 = rows[0][0]
        if not c0 or not before.endswith(c0):
            continue
        if not rows[0][1] or rows[0][1] not in stem:
            continue
        best = rows
        break
    if not best:
        return None, '表格未匹配（before尾=%r）' % before[-20:]
    # 去掉 before 里被吃进去的首格
    pref = before[:len(before) - len(best[0][0])].rstrip()
    # 去掉 after 开头被吃进去的末格文字尾巴
    lastcell = best[-1][-1]
    tail = re.search(u'[0-9．.%]+$', lastcell)
    if tail and after.startswith(tail.group(0)):
        after = after[len(tail.group(0)):].lstrip()
    # 单元格修正：0 9 → 0.09 形态（小数点曾是图片）
    fixed = []
    for r in best:
        cells = []
        for c in r:
            if re.fullmatch(u'0[0-9]{2}', c) and IMG.search(stem):
                c = u'0.' + c[1:]
            cells.append(c)
        fixed.append(cells)
    tbl = '\n'.join(' | '.join(cells) for cells in fixed)
    new = (pref + '\n\n' + tbl + '\n\n' + after).strip() if pref else (tbl + '\n\n' + after).strip()
    return new, 'ok'


IDS = [1243106, 4276, 29079, 73718, 12543, 9358, 70418]
rows = cur.execute('select q.id,q.stem,r.path from questions q join resources r on r.id=q.resource_id where q.id in (%s)'
                   % ','.join(map(str, IDS))).fetchall()
ok = 0
for r in rows:
    new, why = rebuild(r['stem'] or '', r['path'])
    print('=' * 70)
    print('#%s %s' % (r['id'], why))
    if new:
        ok += 1
        print('  旧: %r' % (r['stem'] or '')[:150])
        print('  新: %r' % new[:300])
print('\n成功 %d / %d' % (ok, len(rows)))
con.close()
