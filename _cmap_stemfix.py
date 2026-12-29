# -*- coding: utf-8 -*-
u"""题干定点补字：只把 stem 里的 U+FFFD 用同卷重抽文本的对应字符补上，id/答案/选项都不动。
用法: python _cmap_stemfix.py --dry 27066 739754     (默认 --apply 写库)
"""
import sqlite3, sys, re, json, time, difflib
sys.stdout.reconfigure(encoding='utf-8')
import textkit

FFFD = u'\ufffd'
SKIP = re.compile(u'[\s，。、；：？！（）()【】\\[\\]．.…·“”"\'|]+')
DRY = '--dry' in sys.argv
vols = [int(x) for x in sys.argv[1:] if x.isdigit()]


def skel(s):
    return SKIP.sub('', (s or '').replace(FFFD, ''))


def fill_line(old, new):
    """DP 对齐：old 的 FFFD 位置取 new 对应字符。返回 (新串, 填充数|None)"""
    n, m = len(old), len(new)
    if n == 0 or m == 0:
        return None, 0
    # 代价矩阵（滚动两行，回溯用整表但行数小）
    INF = 9e9
    cost = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        cost[i][0] = i * 1.0
    for j in range(1, m + 1):
        cost[0][j] = j * 0.6
    for i in range(1, n + 1):
        ci = old[i - 1]
        row = cost[i]
        prow = cost[i - 1]
        for j in range(1, m + 1):
            cj = new[j - 1]
            sub = 0.0 if (ci == FFFD or ci == cj) else 1.0
            row[j] = min(prow[j - 1] + sub, prow[j] + 1.0, row[j - 1] + 0.6)
    # 回溯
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
    if not fills:
        return None, 0
    out = []
    for k, ch in enumerate(old):
        out.append(fills.get(k, ch))
    return u''.join(out), len(fills)


def best_line(old, lines):
    if FFFD not in old:
        return None
    osk = skel(old)
    if len(osk) < 4:
        return None
    best, br = None, 0.0
    for ln in lines:
        nsk = skel(ln)
        if not nsk or abs(len(nsk) - len(osk)) > max(6, len(osk) * 0.6):
            continue
        r = difflib.SequenceMatcher(None, osk, nsk).quick_ratio()
        if r < 0.5:
            continue
        r = difflib.SequenceMatcher(None, osk, nsk).ratio()
        if r > br:
            best, br = ln, r
    return (best, br) if best else None


c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
c.execute('CREATE TABLE IF NOT EXISTS _cmap_stem_bak(qid INT PRIMARY KEY, rid INT, old_stem TEXT, new_stem TEXT, at TEXT)')
now = time.strftime('%Y-%m-%d %H:%M')
tot_q = tot_f = 0
for rid in vols:
    r = c.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    from textkit import extract_text_lines
    lines, _ = extract_text_lines(r['path'], media_dir=None, prefix='r')
    qs = c.execute('SELECT id,seq,stem FROM questions WHERE resource_id=? AND pickable=1 AND stem LIKE ?',
                   (rid, u'%' + FFFD + u'%')).fetchall()
    print('=' * 72)
    print(u'卷 %s %s  含乱码题 %d，重抽 %d 行' % (rid, (r['name'] or '')[:40], len(qs), len(lines)))
    for q in qs:
        old = q['stem'] or ''
        parts = old.split(u'\n')
        newparts = []
        nf = 0
        for p in parts:
            if FFFD not in p:
                newparts.append(p); continue
            hit = best_line(p, lines)
            if not hit:
                newparts.append(p); continue
            nl, br = hit
            filled, n = fill_line(p, nl)
            if filled and n:
                newparts.append(filled); nf += n
            else:
                newparts.append(p)
        new = u'\n'.join(newparts)
        if nf:
            tot_q += 1; tot_f += nf
            if DRY:
                print(u'  题%s 补 %d 字' % (q['id'], nf))
                print(u'    旧: %r' % old[:110])
                print(u'    新: %r' % new[:110])
            else:
                c.execute('INSERT OR REPLACE INTO _cmap_stem_bak VALUES(?,?,?,?,?)', (q['id'], rid, old, new, now))
                c.execute('UPDATE questions SET stem=? WHERE id=?', (new, q['id']))
    if not DRY:
        c.commit()
print()
print(u'补字题 %d，补字符 %d' % (tot_q, tot_f))
