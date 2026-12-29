# -*- coding: utf-8 -*-
"""R01 字段级刷新：重解析该卷 → 按题号+题干前缀匹配原题 → 只替换 stem/answer/analysis
用法: python _r01_fix.py [--run] [--limit N]
默认 dry run，只统计与抽样。
"""
import sys, os, re, sqlite3, json, datetime
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import parser as P

DB = r'E:\jin\netclass\data\app.db'
RUN = '--run' in sys.argv
LIM = 0
if '--limit' in sys.argv:
    LIM = int(sys.argv[sys.argv.index('--limit') + 1])

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
rids = [r[0] for r in c.execute("SELECT DISTINCT resource_id FROM questions WHERE stem LIKE '%1 1 1%' ORDER BY resource_id")]
print('需刷新的卷 %d' % len(rids))
if LIM:
    rids = rids[:LIM]
TODAY = datetime.datetime.now().strftime('%Y%m%d')

KEY = lambda s: re.sub(u'[\\s　]+', '', s or '')[:10]
rows_bak = []
n_upd = 0
n_skip = 0
sample = []

for rid in rids:
    res = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    if not res:
        continue
    olds = c.execute('SELECT id,seq,stem,answer,analysis FROM questions WHERE resource_id=? ORDER BY seq', (rid,)).fetchall()
    if not olds:
        continue
    try:
        st, qs, msg, nimg = P.parse_resource(dict(res), dry=True)
    except TypeError:
        try:
            st, qs, msg, nimg = P.parse_resource(dict(res))
        except Exception as e:
            n_skip += 1
            continue
    except Exception:
        n_skip += 1
        continue
    if not qs:
        n_skip += 1
        continue
    newmap = {}
    for q in qs:
        k = KEY(q.get('stem') or '')
        if k:
            newmap.setdefault(k, q)
    for o in olds:
        k = KEY(o['stem'])
        q = newmap.get(k)
        if not q:
            continue
        ns = (q.get('stem') or '').strip()
        if not ns or ns == (o['stem'] or '').strip():
            continue
        if abs(len(ns) - len(o['stem'] or '')) > max(40, 0.7 * len(o['stem'] or '')):
            continue
        n_upd += 1
        if len(sample) < 6:
            sample.append((o['id'], rid, (o['stem'] or '')[:70], ns[:70]))
        rows_bak.append([o['id'], rid, o['stem'], o['answer'], o['analysis'], ns, q.get('answer') or '', q.get('analysis') or ''])
        if RUN:
            c.execute('UPDATE questions SET stem=?, answer=?, analysis=? WHERE id=?',
                      (ns, q.get('answer') or o['answer'] or '', q.get('analysis') or o['analysis'] or '', o['id']))
    if RUN:
        c.commit()

print('可刷新 %d 题，跳过卷 %d' % (n_upd, n_skip))
for s in sample:
    print('  #%d rid=%d\n    旧: %s\n    新: %s' % tuple(s))
if RUN:
    c.execute('CREATE TABLE IF NOT EXISTS _r01_bak_%s (id INTEGER PRIMARY KEY, resource_id INT, stem TEXT, answer TEXT, analysis TEXT)' % TODAY)
    for row in rows_bak:
        c.execute('INSERT OR REPLACE INTO _r01_bak_%s(id,resource_id,stem,answer,analysis) VALUES(?,?,?,?,?)' % TODAY,
                  (row[0], row[1], row[2], row[3], row[4]))
    c.commit()
    print('备份 _r01_bak_%s 写入 %d 行' % (TODAY, len(rows_bak)))
else:
    print('（dry run）')
