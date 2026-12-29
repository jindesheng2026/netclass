# -*- coding: utf-8 -*-
u"""题干定点补字 v2：整题骨架对齐（不是逐行），只接受数学变量类字符
用法: python _cmap_stemfix2.py --dry 27066     (--apply 写库)
"""
import sqlite3, sys, re, difflib, time
sys.stdout.reconfigure(encoding='utf-8')
import textkit, parser, parse_v2

FFFD = u'\ufffd'
SKIP = re.compile(u'[\\s，。、；：？！（）()【】\\[\\]．.…·“”"\'|>＜＝=]+')
ALLOW = set(u'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ') | set(u'π')
DRY = '--dry' in sys.argv
vols = [int(x) for x in sys.argv[1:] if x.isdigit()]


def skel(s):
    return SKIP.sub('', (s or '').replace(FFFD, ''))


def dp_fill(old, new):
    n, m = len(old), len(new)
    INF = 1e9
    cost = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        cost[i][0] = i
    for j in range(1, m + 1):
        cost[0][j] = j * 0.7
    for i in range(1, n + 1):
        ci = old[i - 1]
        for j in range(1, m + 1):
            cj = new[j - 1]
            sub = 0.0 if (ci == FFFD or ci == cj) else 1.0
            cost[i][j] = min(cost[i - 1][j - 1] + sub, cost[i - 1][j] + 1.0, cost[i][j - 1] + 0.7)
    i, j = n, m
    fills = {}
    while i > 0 and j > 0:
        ci, cj = old[i - 1], new[j - 1]
        sub = 0.0 if (ci == FFFD or ci == cj) else 1.0
        if abs(cost[i][j] - (cost[i - 1][j - 1] + sub)) < 1e-9:
            if ci == FFFD:
                fills[i - 1] = cj
            i -= 1; j -= 1
        elif abs(cost[i][j] - (cost[i - 1][j] + 1.0)) < 1e-9:
            i -= 1
        else:
            j -= 1
    out = [fills.get(k, ch) for k, ch in enumerate(old)]
    return u''.join(out), fills, cost[n][m]


c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
c.execute('CREATE TABLE IF NOT EXISTS _cmap_stem_bak(qid INT PRIMARY KEY, rid INT, old_stem TEXT, new_stem TEXT, at TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
stat = {'vol': 0, 'q': 0, 'filled': 0, 'leave': 0}

for rid in vols:
    r = c.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    lines, _ = textkit.extract_text_lines(r['path'], media_dir=None, prefix='r')
    lines = parse_v2.prep_lines(lines)
    newqs = parser.parse_lines(lines, unit_hint='', subject='数学')
    oldqs = c.execute("SELECT id,seq,stem FROM questions WHERE resource_id=? AND pickable=1 AND stem LIKE ?",
                      (rid, u'%' + FFFD + u'%')).fetchall()
    print('=' * 72)
    print(u'卷 %s %s  乱码题 %d，新题块 %d' % (rid, (r['name'] or '')[:38], len(oldqs), len(newqs)))
    stat['vol'] += 1
    for q in oldqs:
        old = q['stem'] or ''
        osk = skel(old)
        best, br = None, 0.0
        for nq in newqs:
            nsk = skel(nq.get('stem'))
            if not nsk or abs(len(nsk) - len(osk)) > max(10, len(osk) * 0.5):
                continue
            r0 = difflib.SequenceMatcher(None, osk, nsk).ratio()
            if r0 > br:
                best, br = nq, r0
        if not best or br < 0.70:
            print(u'  题%s 跳过（无对应题块，最佳 %.2f）' % (q['id'], br))
            stat['leave'] += 1
            continue
        newstem = best.get('stem') or ''
        filled, fills, cst = dp_fill(old, newstem)
        okf = {k: v for k, v in fills.items() if v in ALLOW}
        nf = len(okf)
        nfffd = old.count(FFFD)
        if nf == 0:
            print(u'  题%s 跳过（对齐无可用字，对应 %.2f）' % (q['id'], br))
            stat['leave'] += 1
            continue
        nf2 = u''.join([okf.get(k, ch) for k, ch in enumerate(old)])
        # 只填字母类；其余 FFFD 保留
        nf3 = []
        for k, ch in enumerate(old):
            if ch == FFFD:
                nf3.append(okf.get(k, ch))
            else:
                nf3.append(ch)
        new = u''.join(nf3)
        stat['q'] += 1; stat['filled'] += nf
        left = new.count(FFFD)
        print(u'  题%s 对应 %.2f 代价%.1f 补%d/%d 剩%d' % (q['id'], br, cst, nf, nfffd, left))
        print(u'    旧: %r' % old[:100])
        print(u'    新: %r' % new[:100])
        if not DRY and new != old:
            c.execute('INSERT OR REPLACE INTO _cmap_stem_bak VALUES(?,?,?,?,?)', (q['id'], rid, old, new, now))
            c.execute('UPDATE questions SET stem=? WHERE id=?', (new, q['id']))
    if not DRY:
        c.commit()
print()
print(u'卷%d 补字题%d 补字符%d 跳过%d' % (stat['vol'], stat['q'], stat['filled'], stat['leave']))
