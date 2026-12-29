# -*- coding: utf-8 -*-
u"""v7：按标题出现顺序精确切套（前 N 个=题目标题，后 N 个=答案标题）"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser, importlib
v6 = importlib.import_module('_p0_v6') if False else None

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
    keys = [k for _, k in ts]
    n = len(ts)
    half = None
    # 找重复点：keys[i] 与 keys[i-half] 相同开始重复
    for h in range(n // 2, 2, -1):
        if all(keys[i] == keys[i - h] for i in range(h, min(2 * h, n))):
            half = h
            break
    print(u'rid=%s 标题%d个 周期=%s 首个答案标题@%s' % (rid, n, half, ts[half][0] if half else None))
    for j, (i, k) in enumerate(ts):
        print(u'   #%-2d [%5d] %s' % (j, i, k[:30]))
    tot_q = tot_a = 0
    for k in range(half or 0):
        qa, qb = ts[k][0], (ts[k + 1][0] if k + 1 < n and k + 1 < (half or 0) + 1 else (ts[half][0] if half else len(lines)))
        qb = ts[k + 1][0] if k + 1 < half else ts[half][0]
        aa = ts[half + k][0]
        ab = ts[half + k + 1][0] if half + k + 1 < n else len(lines)
        qs = parser.parse_lines(lines[qa:qb], subject=(r['subject'] or ''), keep_num=True)
        if isinstance(qs, tuple):
            qs = qs[0]
        ans = parse_ans_block(lines[aa:ab])
        got = sum(1 for q in qs if (ans.get(q.get('seq')) or '').strip())
        tot_q += len(qs); tot_a += got
        print(u'   %-22s 题%3d 答案项%3d 配上%3d' % (ts[k][1][:22], len(qs), len(ans), got))
    print(u'   合计 题%d 配答案%d' % (tot_q, tot_a))
