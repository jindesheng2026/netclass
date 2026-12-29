# -*- coding: utf-8 -*-
"""R4 解析重复句：句级去重（≥12 字的句子重复只留首次）。单题模式 id=... / 批量 --all"""
import sqlite3, re, sys
DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv
c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
SPLIT = re.compile(r'([。；;！？!?\n．.])')


def dedup(txt):
    parts = SPLIT.split(txt)
    seen, out, changed, removed = set(), [], False, []
    for k in range(0, len(parts) - 1, 2):
        sent, sep = parts[k], parts[k + 1]
        s = sent.strip()
        if len(s) >= 12 and s in seen:
            changed = True
            removed.append(s[:60])
            continue
        if len(s) >= 12:
            seen.add(s)
        out.append(sent + sep)
    if len(parts) % 2:
        out.append(parts[-1])
    return ''.join(out), changed, removed


if '--all' in sys.argv:
    rows = c.execute("SELECT id, analysis FROM questions WHERE LENGTH(analysis)>=40").fetchall()
    plan = []
    for r in rows:
        n, ch, rm = dedup(r['analysis'])
        if ch and len(n) >= 20:
            plan.append((r['id'], r['analysis'], n, rm))
    print('全库 analysis≥40 字 %d 题，可去重 %d 题' % (len(rows), len(plan)))
    for p in plan[:4]:
        print('  #%d 原%d字 → %d字 删: %s' % (p[0], len(p[1]), len(p[2]), p[3][0] if p[3] else ''))
        print('    删掉的重复句：%s' % (p[1][:0] or '略'))
    if RUN and plan:
        c.execute("CREATE TABLE IF NOT EXISTS _anadedup_bak_20261210 (id INTEGER PRIMARY KEY, analysis TEXT)")
        for qid, old, new, _rm in plan:
            c.execute("INSERT OR REPLACE INTO _anadedup_bak_20261210(id,analysis) VALUES(?,?)", (qid, old))
            c.execute("UPDATE questions SET analysis=? WHERE id=?", (new, qid))
        c.commit()
        print('已去重 %d 题' % len(plan))
    sys.exit(0)

qid = 2123359
r = c.execute('SELECT id, analysis FROM questions WHERE id=?', (qid,)).fetchone()
new, ch = dedup(r['analysis'])
print('#%d 原%d字 → %d字 changed=%s' % (qid, len(r['analysis']), len(new), ch))
print('\n修后：\n%s' % new[:400])
if RUN and ch:
    c.execute("CREATE TABLE IF NOT EXISTS _anadedup_bak_20261210 (id INTEGER PRIMARY KEY, analysis TEXT)")
    c.execute("INSERT OR REPLACE INTO _anadedup_bak_20261210(id,analysis) VALUES(?,?)", (qid, r['analysis']))
    c.execute("UPDATE questions SET analysis=? WHERE id=?", (new, qid))
    c.commit()
    print('已写库')
