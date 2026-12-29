# -*- coding: utf-8 -*-
"""0 题卷：先看原文抽取出来有多少字、parse_lines 能切出几题（只读，不写库）"""
import os, sys, sqlite3
os.chdir(r"E:\jin\netclass")
sys.path.insert(0, r"E:\jin\netclass")
import db, parser, textkit
from parse_v2 import prep_lines
import config

MEDIA = config.MEDIA_DIR
conn = sqlite3.connect(r"data/app.db"); conn.row_factory = sqlite3.Row
for rid in (43660, 58344, 58346, 34775):
    r = dict(conn.execute("SELECT * FROM resources WHERE id=?", (rid,)).fetchone())
    d = os.path.join(MEDIA, str(rid))
    os.makedirs(d, exist_ok=True)
    try:
        lines, _ = textkit.extract_text_lines(r['path'], d, 'p%d' % rid)
        flat = []
        for x in lines:
            flat.extend(x if isinstance(x, (list, tuple)) else [x])
        lines = prep_lines(flat)
        tl = sum(len(x) for x in lines)
        qs = parser.parse_lines(lines, unit_hint=r['unit'] or '', subject=r['subject'] or '数学')
        print("卷 %-6s 行 %-5d 字 %-6d 切出 %d 题 | %s" % (rid, len(lines), tl, len(qs), (r['name'] or '')[:34]))
        for q in qs[:2]:
            print("    题%d %s | %s" % (q['seq'], (q['stem'] or '')[:50].replace('\n',' '), (q.get('answer') or '')[:20]))
    except Exception as e:
        print("卷 %-6s 异常 %s" % (rid, e))
