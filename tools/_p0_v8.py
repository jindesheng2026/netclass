# -*- coding: utf-8 -*-
u"""v8：按「专题X」前缀配对 题目段 <-> 答案段（题目段=20 个，答案段=21 个）"""
import os, sys, sqlite3, re
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser

TITLE = re.compile(u'^\\s*(专题[一二三四五六七八九十0-9]+|第[一二三四五六七八九十]+章|单元[一二三四五六七八九十]+)')
PREF = re.compile(u'(专题[一二三四五六七八九十]+|第[一二三四五六七八九十]+章|单元[一二三四五六七八九十]+)')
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
            ans[int(m1.group(1))] = m1.group(2); cur = None; continue
        ms = KEY.findall(s)
        if len(ms) >= 2:
            for a, b in ms:
                ans[int(a)] = b
            cur = None; continue
        m = parser.NUM_LINE.match(s)
        if m:
            cur = int(m.group(1)); ans[cur] = m.group(2).strip()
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
    pres = [PREF.match(k).group(1) if PREF.match(k) else k for _, k in ts]
    # 分两簇：以「专题一」第二次出现为界
    split = next(j for j, p in enumerate(pres) if j > 0 and p == pres[0])
    print(u'rid=%s 标题%d 分界=%d(%s)' % (rid, len(ts), split, ts[split][1][:20]))
    qset = {pres[i]: (ts[i][0], ts[i + 1][0] if i + 1 < split else ts[split][0]) for i in range(split)}
    aset = {pres[j]: (ts[j][0], ts[j + 1][0] if j + 1 < len(ts) else len(lines)) for j in range(split, len(ts))}
    tot_q = tot_a = 0
    out = []
    for p in qset:
        if p not in aset:
            print(u'   %s 无答案段' % p); continue
        qa, qb = qset[p]; aa, ab = aset[p]
        qs = parser.parse_lines(lines[qa:qb], subject=(r['subject'] or ''), keep_num=True)
        if isinstance(qs, tuple):
            qs = qs[0]
        ans = parse_ans_block(lines[aa:ab])
        got = 0
        for q in qs:
            n = q.get('seq')
            if (ans.get(n) or '').strip():
                q['answer'] = ans[n]; got += 1
        tot_q += len(qs); tot_a += got
        print(u'   %-10s 题%3d 答案项%3d 配%3d' % (p, len(qs), len(ans), got))
        out.extend(qs)
    print(u'   合计 题%d 配答案%d' % (tot_q, tot_a))
    json_path = os.path.join(ROOT, 'data', 'export', 'p0_v8_%d.json' % rid)
    import json
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False)
    print(u'   写出 %s' % json_path)
