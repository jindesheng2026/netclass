# -*- coding: utf-8 -*-
"""全库扫描：选择题选项缺失/残缺"""
import os, sys, json, sqlite3
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()

rows = cur.execute("SELECT id, resource_id, seq, qtype, stem, options FROM questions WHERE qtype IN ('choice','multi')").fetchall()
print('选择题总数', len(rows))
cnt = {'empty': 0, 'lt4': 0, 'blank_item': 0, 'stub_item': 0, 'ok': 0}
bad = []
for qid, rid, seq, qt, stem, opts in rows:
    try:
        o = json.loads(opts or '[]')
    except Exception:
        o = []
    if not o:
        cnt['empty'] += 1; bad.append((qid, rid, seq, 'empty', len(stem or ''), 0)); continue
    if len(o) < 4:
        cnt['lt4'] += 1; bad.append((qid, rid, seq, 'lt%d' % len(o), len(stem or ''), len(o))); continue
    blanks = [i for i, x in enumerate(o) if not (x or '').strip()]
    if blanks:
        cnt['blank_item'] += 1; bad.append((qid, rid, seq, 'blank%s' % blanks, len(stem or ''), len(o))); continue
    stubs = [i for i, x in enumerate(o) if len((x or '').strip()) <= 2 and not (x or '').strip().startswith('【IMG')]
    if stubs and len(stubs) >= 2:
        cnt['stub_item'] += 1; bad.append((qid, rid, seq, 'stub%s' % stubs, len(stem or ''), len(o))); continue
    cnt['ok'] += 1
print(cnt)
print('\n可疑前 40：')
for b in bad[:40]:
    print('  #%-9s rid=%-6s seq=%-3s %-12s stem=%d字' % b)
import collections
print('\n按卷聚集 TOP15：')
for rid, n in collections.Counter(b[1] for b in bad).most_common(15):
    nm = cur.execute("SELECT name FROM resources WHERE id=?", (rid,)).fetchone()
    print('  rid=%-6s %3d条  %s' % (rid, n, (nm[0] if nm else '')[:50]))
print('\n这4题命中情况：')
for qid in (990085, 990088, 990090, 990093):
    print(qid, [b for b in bad if b[0] == qid])
con.close()
