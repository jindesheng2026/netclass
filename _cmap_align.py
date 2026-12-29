# -*- coding: utf-8 -*-
u"""对齐诊断：库内题(src_seq) vs 重抽题块的题号，看能否逐题对位"""
import sqlite3, sys, re
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser, parse_v2

BAD = re.compile(u'[\ufffd\ud800-\udfff]')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row

for rid in [int(x) for x in sys.argv[1:] if x.isdigit()] or [17640]:
    r = c.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    print('=' * 70)
    print(u'卷 %s %s' % (rid, (r['name'] or '')[:44]))
    old = c.execute('SELECT id,seq,src_seq,stem FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq', (rid,)).fetchall()
    print(u'库内 %d 题：' % len(old))
    for x in old[:14]:
        s = (x['stem'] or '').replace(u'\n', u'|')
        print(u'  seq=%s src_seq=%s %r%s' % (x['seq'], x['src_seq'], s[:46], u'  <<乱码' if BAD.search(s) else ''))
    lines, _ = textkit.extract_text_lines(r['path'], media_dir=None, prefix='r')
    lines = parse_v2.prep_lines(lines)
    qs = parser.parse_lines(lines, unit_hint='', subject='数学', keep_num=True)
    print(u'重抽 %d 题块：' % len(qs))
    for q in qs[:14]:
        print(u'  num=%r %r' % (q.get('num'), re.sub(u'\n', u'|', q.get('stem') or '')[:46]))
