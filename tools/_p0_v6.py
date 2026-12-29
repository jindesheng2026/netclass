# -*- coding: utf-8 -*-
u"""v6：标题配对；题目段单独解析；答案段自解析成 {题号:答案} 再按题号回填"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

TITLE = re.compile(u'^\\s*(专题[一二三四五六七八九十0-9]+|第[一二三四五六七八九十]+章|单元[一二三四五六七八九十]+)')
KEY = re.compile(u'(\\d{1,3})\\s*[.．、]\\s*([A-D])(?![A-Za-z])')
ONE = re.compile(u'^(\\d{1,3})\\s*[.．、]\\s*([A-D])$')


def norm(s):
    return re.sub(u'\\s+', u'', s)


def parse_ans_block(seg):
    ans, cur = {}, None
    for ln in seg:
        s = ln.strip()
        if not s:
            continue
        m1 = ONE.match(s)
        if m1:
            ans[int(m1.group(1))] = m1.group(2)
            cur = None
            continue
        ms = KEY.findall(s)
        if len(ms) >= 2:
            for a, b in ms:
                ans[int(a)] = b
            cur = None
            continue
        m = parser.NUM_LINE.match(s)
        if m:
            cur = int(m.group(1))
            ans[cur] = m.group(2).strip()
        elif cur is not None:
            ans[cur] = (ans[cur] + u' ' + s).strip()
    return ans


for rid in [int(x) for x in sys.argv[1:]] or [14613]:
    c = sqlite3.connect(r'data/app.db', timeout=60)
    c.row_factory = sqlite3.Row
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    media = os.path.join(ROOT, 'data', 'media', str(rid))
    os.makedirs(media, exist_ok=True)
    lines, _ = textkit.extract_text_lines(r['path'], media, 'p%d' % rid)
    ts = [(i, norm(lines[i])) for i, l in enumerate(lines) if TITLE.match(l)]
    groups = {}
    for i, k in ts:
        groups.setdefault(k, []).append(i)
    tot_q = tot_a = 0
    for k, idxs in groups.items():
        if len(idxs) < 2:
            continue
        a, b = idxs[0], idxs[1]
        end = min([x for x, _ in ts if x > b] + [len(lines)])
        qs = parser.parse_lines(lines[a:b], subject=(r['subject'] or ''), keep_num=True)
        if isinstance(qs, tuple):
            qs = qs[0]
        ans = parse_ans_block(lines[b:end])
        na = 0
        for q in qs:
            n = q.get('seq')
            if n in ans and (ans[n] or '').strip():
                na += 1
        tot_q += len(qs); tot_a += na
        print(u'   %-24s 题%3d 答案段%3d项 配上%3d' % (k[:24], len(qs), len(ans), na))
    print(u'   合计 题%d 配上答案%d' % (tot_q, tot_a))
