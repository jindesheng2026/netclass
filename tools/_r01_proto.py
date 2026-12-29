# -*- coding: utf-8 -*-
"""R01 原型 v5：整行重建 —— 竖排分数 / 上下标 / 行聚合"""
import sys, sqlite3, collections, re
import pdfplumber

SUB = str.maketrans('0123456789+-=()', '₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎')
SUP = str.maketrans('0123456789+-=()', '⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾')


def base_of(ch):
    m = ch.get('matrix') or (0, 0, 0, 0, 0, 0)
    return m[5]


def hline_ys(page):
    ys = []
    for l in page.lines:
        if abs(l['top'] - l['bottom']) < 1.5 and abs(l['x1'] - l['x0']) > 2:
            ys.append((l['top'] + l['bottom']) / 2)
    for r in page.rects:
        if r['height'] < 3 and r['width'] > 2:
            ys.append((r['top'] + r['bottom']) / 2)
    return ys


def tokens(page, tol=2.0, gap_ratio=0.55):
    chars = [c for c in page.chars if c['text'].strip()]
    body = collections.Counter(round(c['size'], 1) for c in chars).most_common(1)[0][0]
    cl = []
    for c in sorted(chars, key=lambda c: -base_of(c)):
        b = base_of(c)
        if cl and abs(cl[-1]['b'] - b) <= tol:
            cl[-1]['cs'].append(c)
        else:
            cl.append({'b': b, 'cs': [c]})
    toks = []
    for L in cl:
        cs = sorted(L['cs'], key=lambda c: c['x0'])
        cur = [cs[0]]
        for c in cs[1:]:
            if c['x0'] - cur[-1]['x1'] > body * gap_ratio:
                toks.append({'b': L['b'], 'cs': cur})
                cur = [c]
            else:
                cur.append(c)
        toks.append({'b': L['b'], 'cs': cur})
    for t in toks:
        t['x0'] = min(c['x0'] for c in t['cs'])
        t['x1'] = max(c['x1'] for c in t['cs'])
        t['top'] = min(c['top'] for c in t['cs'])
        t['bot'] = max(c['bottom'] for c in t['cs'])
        t['sz'] = round(max(c['size'] for c in t['cs']), 1)
        t['txt'] = ''.join(c['text'] for c in t['cs'])
    return toks, body


def rebuild_rows(page, tol=2.0, gap_ratio=0.55, verbose=False):
    toks, body = tokens(page, tol, gap_ratio)
    hys = hline_ys(page)
    used = set()
    units = []          # (y, x0, x1, text, order_key)
    # 1) 竖排分数：上下同列、字号相当、中间有横线
    for i, lo in enumerate(toks):
        if i in used:
            continue
        for j, up in enumerate(toks):
            if j in used or j == i:
                continue
            dh = up['b'] - lo['b']
            if not (6 < dh < 22):
                continue
            if max(up['sz'], lo['sz']) / min(up['sz'], lo['sz']) > 1.35:
                continue
            lc, uc = (lo['x0'] + lo['x1']) / 2, (up['x0'] + up['x1']) / 2
            if abs(lc - uc) > max(5, (lo['x1'] - lo['x0']) * 0.5):
                continue
            wl, wu = lo['x1'] - lo['x0'], up['x1'] - up['x0']
            if abs(wl - wu) > max(5, 0.45 * max(wl, wu)):
                continue
            if re.search(u'[\\u4e00-\\u9fff]', lo['txt'] + up['txt']):
                continue
            has_line = any(lo['b'] + 1 <= y <= up['b'] - 1 for y in hys)
            if not has_line and max(len(lo['txt']), len(up['txt'])) > 4:
                continue
            # 归属行：夹在两者之间、字号正常的正文行；没有就用分母行
            ymid = lo['b']
            for t in toks:
                if j in used or t is lo or t is up:
                    continue
                if lo['b'] < t['b'] < up['b'] and t['sz'] > body * 0.8:
                    ymid = t['b']
                    break
            units.append((ymid, lo['x0'], lo['x1'],
                          '%s/%s' % (up['txt'].strip(), lo['txt'].strip()), 0))
            used.add(i); used.add(j)
            if verbose:
                print('  FRAC %s/%s  x=%.1f' % (up['txt'], lo['txt'], lo['x0']))
            break
    # 2) 上下标：小字号块贴在大字号块后面
    for k, t in enumerate(toks):
        if k in used:
            continue
        if t['sz'] <= body * 0.80 and len(t['txt']) <= 5 and not re.search(u'[\\u4e00-\\u9fff]', t['txt']):
            nb = [o for m, o in enumerate(toks) if m not in used and o['sz'] > body * 0.80
                  and abs(o['b'] - t['b']) < body * 0.85
                  and -0.9 * body <= t['x0'] - o['x1'] <= 0.35 * body
                  and not re.search(u'[\\u4e00-\\u9fff]', o['txt'][-2:])]
            if nb:
                host = min(nb, key=lambda o: abs(o['x1'] - t['x0']))
                lift = t['b'] - host['b']
                if 2.5 <= abs(lift) <= body * 0.85:
                    kind = 'sup' if lift > 0 else 'sub'
                    host['txt'] += t['txt'].translate(SUP if kind == 'sup' else SUB)
                    host['x1'] = max(host['x1'], t['x1'])
                    used.add(k)
                    if verbose:
                        print('  %s %s -> %s' % (kind.upper(), t['txt'], host['txt']))
    # 3) 剩余块
    for k, t in enumerate(toks):
        if k in used:
            continue
        units.append((t['b'], t['x0'], t['x1'], t['txt'], 0))
    # 4) 行聚合
    units.sort(key=lambda u: -u[0])
    rows = []
    for u in units:
        y, x0, x1, txt = u[0], u[1], u[2], u[3]
        if rows and abs(rows[-1]['y'] - y) <= body * 0.55:
            rows[-1]['us'].append(u)
        else:
            rows.append({'y': y, 'us': [u]})
    out = []
    for r in rows:
        us = sorted(r['us'], key=lambda u: u[1])
        buf, prev_x1 = [], None
        for u in us:
            if prev_x1 is not None and u[1] - prev_x1 > body * 0.55 and buf and not buf[-1].endswith(' '):
                buf.append(' ')
            buf.append(u[3])
            prev_x1 = u[2]
        txt = ''.join(buf).strip()
        if txt:
            out.append([txt, r['y'], r['y']])
    return out, body


if __name__ == '__main__':
    db = sqlite3.connect(r'E:\jin\netclass\data\app.db')
    db.row_factory = sqlite3.Row
    rid = int(sys.argv[1]); pg = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    p = db.execute('SELECT path FROM resources WHERE id=?', (rid,)).fetchone()['path']
    with pdfplumber.open(p) as pdf:
        rows, body = rebuild_rows(pdf.pages[pg], verbose=True)
        print('body=%.1f 行=%d' % (body, len(rows)))
        for r in rows:
            print('y=%6.1f | %s' % (r[1], r[0][:100]))
