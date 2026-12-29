# -*- coding: utf-8 -*-
u"""v5：同标题配对（题目段 + 同名答案段），逐套解析"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

TITLE = re.compile(u'^\\s*(专题[一二三四五六七八九十0-9]+|第[一二三四五六七八九十]+章|单元[一二三四五六七八九十]+)')


def norm(s):
    return re.sub(u'\\s+', u'', s)


for rid in [int(x) for x in sys.argv[1:]] or [14613]:
    c = sqlite3.connect(r'data/app.db', timeout=60)
    c.row_factory = sqlite3.Row
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    ts = [(i, norm(lines[i])) for i, l in enumerate(lines) if TITLE.match(l)]
    # 同名分组，保留出现顺序
    groups = {}
    for i, k in ts:
        groups.setdefault(k, []).append(i)
    tot_q = tot_a = 0
    for k, idxs in groups.items():
        if len(idxs) < 2:
            # 单个：题目段（若后面紧跟答案块则带上）
            seg = lines[idxs[0]: (min([x for x, _ in ts if x > idxs[0]] + [len(lines)]) if any(x > idxs[0] for x, _ in ts) else len(lines))]
            src = u'单段'
        else:
            a, b = idxs[0], idxs[1]
            end = min([x for x, _ in ts if x > b] + [len(lines)])
            seg = lines[a:b] + lines[b:end]
            src = u'配对'
        qs = parser.parse_lines(seg, subject=(r['subject'] or ''), keep_num=True)
        if isinstance(qs, tuple):
            qs = qs[0]
        na = sum(1 for q in qs if (q.get('answer') or u'').strip())
        tot_q += len(qs); tot_a += na
        print(u'   %s 题%3d 答案%3d | %s' % (src, len(qs), na, k[:26]))
    print(u'   合计 题%d 答案%d' % (tot_q, tot_a))
