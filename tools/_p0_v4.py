# -*- coding: utf-8 -*-
u"""v4：按「专题X」标题切套，逐套解析"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

TITLE = re.compile(u'^\\s*(专题[一二三四五六七八九十0-9]+|第[一二三四五六七八九十]+章|单元[一二三四五六七八九十]+)')

for rid in [int(x) for x in sys.argv[1:]] or [14613]:
    c = sqlite3.connect(r'data/app.db', timeout=60)
    c.row_factory = sqlite3.Row
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    ts = [i for i, l in enumerate(lines) if TITLE.match(l)]
    print(u'rid=%s 行%d 标题%d个: %s' % (rid, len(lines), len(ts), [lines[i][:14] for i in ts[:6]]))
    bounds = ts + [ts[-1] if ts else len(lines)]
    tot_q = tot_a = 0
    for k in range(len(ts)):
        seg = lines[ts[k]: (ts[k + 1] if k + 1 < len(ts) else len(lines))]
        qs = parser.parse_lines(seg, subject=(r['subject'] or ''), keep_num=True)
        if isinstance(qs, tuple):
            qs = qs[0]
        a = sum(1 for q in qs if (q.get('answer') or u'').strip())
        tot_q += len(qs); tot_a += a
        print(u'   套%-2d 行%-5d 题%3d 答案%3d | %s' % (k, len(seg), len(qs), a, lines[ts[k]][:24]))
    print(u'   合计 题%d 答案%d' % (tot_q, tot_a))
