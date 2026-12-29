# -*- coding: utf-8 -*-
import json
import re
import sqlite3
import sys

sys.path.insert(0, r"E:\jin\netclass")
import textkit

DB = r"E:\jin\netclass\data\app.db"
c = sqlite3.connect(DB)
c.execute("PRAGMA busy_timeout=900000")
apply = '--apply' in sys.argv

TARGETS = [1679229, 1680999]
BAC = []
_cache = {}


def lines_of(path):
    if path not in _cache:
        res = textkit.extract_text_lines(path, media_dir=None)
        _cache[path] = res[0] if isinstance(res, tuple) else res
    return _cache[path]


def to_media(ln, rid):
    return re.sub(u'【IMG:r_(\\w+)\\.(wmf|emf|png|jpe?g)】',
                  lambda m: u'【IMG:p%d_%s.png】' % (rid, m.group(1)), ln)


for q in TARGETS:
    s, a, rid, path = c.execute("select stem,analysis,resource_id,"
                                "(select path from resources where id=q.resource_id) "
                                "from questions q where id=?", (q,)).fetchone()
    lines = lines_of(path)
    idx = None
    for i, ln in enumerate(lines):
        if u'错误步骤的序号' in ln and u'①' not in ln:
            idx = i
            break
    if idx is None:
        print(q, '定位失败')
        continue
    steps = []
    hit5 = False
    for ln in lines[idx + 1: idx + 12]:
        ln = to_media(ln.strip(), rid)
        if not ln:
            if steps and not hit5:
                break
            continue
        steps.append(ln)
        if u'⑤' in ln:
            hit5 = True
            continue
        if hit5 and (u'∴' in ln or not ln):
            break
        if u'∴' in ln:
            break
    new_stem = s.rstrip() + u'\n' + u'\n'.join(steps)
    # 从解析里删掉末尾重复的那段错解
    parts = a.rstrip().split(u'\n解：')
    new_anal = a
    if len(parts) > 1:
        last = parts[-1]
        if u'①' in last and u'⑤' in last:
            new_anal = u'\n解：'.join(parts[:-1]).rstrip()
    print('-' * 70)
    print(q, 'rid', rid, '源行', idx + 1, '..', idx + len(steps))
    print('新增步骤：', u' / '.join(steps)[:160])
    print('解析删段：', len(a), '->', len(new_anal))
    BAC.append((q, s, new_stem, a, new_anal))

json.dump(BAC, open(r"E:\jin\netclass\data\_m08_bac.json", 'w', encoding='utf-8'), ensure_ascii=False)
if apply:
    c.execute("create table if not exists _d446_bak (id INTEGER, field TEXT, old TEXT, new TEXT)")
    rows = []
    for q, s, ns, a, na in BAC:
        rows.append((q, 'stem', s, ns))
        if na != a:
            rows.append((q, 'analysis', a, na))
    c.executemany("insert into _d446_bak values (?,?,?,?)", rows)
    for q, s, ns, a, na in BAC:
        c.execute("update questions set stem=? where id=?", (ns, q))
        if na != a:
            c.execute("update questions set analysis=? where id=?", (na, q))
    c.commit()
    print('已写库', len(BAC), '题，备份行', len(rows))
