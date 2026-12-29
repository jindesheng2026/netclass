# -*- coding: utf-8 -*-
u"""原型：行内上下标标记（只动紧邻前字符、字号偏小、垂直偏移在合理区间的字符）"""
import sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'E:\jin\netclass')
import pdfplumber
from textkit import _SUP_MAP, _SUB_MAP

def mark(page, dbg=False):
    chars = [c for c in page.chars if c['text']]
    if not chars:
        return 0
    body = collections.Counter(round(c['size'], 1) for c in chars).most_common(1)[0][0]
    # 按行分组（top 容差 0.45 body）
    chars.sort(key=lambda c: (round(c['top'] / (body * 0.45)), c['x0']))
    lines = []
    for c in chars:
        if lines and abs(c['top'] - lines[-1][0]['top']) <= body * 0.45:
            lines[-1].append(c)
        else:
            lines.append([c])
    n = 0
    for ln in lines:
        ln.sort(key=lambda c: c['x0'])
        big = [c for c in ln if c['size'] >= body * 0.86]
        if not big:
            continue
        base = max(c['bottom'] for c in big)
        top = min(c['top'] for c in big)
        prev = None
        for c in ln:
            if c['size'] >= body * 0.86:
                prev = c
                continue
            if prev is None or not (0.45 * body <= c['size'] <= 0.86 * body):
                continue
            gap = c['x0'] - prev['x1']
            if gap > body * 0.35 or gap < -body * 0.5:
                continue
            h = c['bottom'] - c['top']
            if h > body * 0.85:
                continue
            up = base - c['bottom']     # 正=偏上
            dn = c['top'] - top         # 正=偏下
            if 0.10 * body < up <= 0.60 * body:
                kind = 'sup'
            elif 0.10 * body < dn <= 0.60 * body:
                kind = 'sub'
            else:
                prev = c
                continue
            mp = _SUP_MAP if kind == 'sup' else _SUB_MAP
            t = c['text'].translate(mp) if len(c['text']) == 1 else c['text']
            if dbg:
                print(u'    %s %r->%r up=%.1f dn=%.1f sz=%.1f gap=%.1f' % (kind, c['text'], t, up, dn, c['size'], gap))
            c['text'] = t
            n += 1
            prev = c
    return n

for rid in (734502,):
    import sqlite3
    c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
    p = c.execute('SELECT path FROM resources WHERE id=?', (rid,)).fetchone()['path']
    with pdfplumber.open(p) as pdf:
        pg = pdf.pages[0]
        print(u'卷%d 第1页 标记前：' % rid)
        for l in pg.extract_text_lines(x_tolerance=2, y_tolerance=4)[:6]:
            print(u'  |', l['text'][:120])
        n = mark(pg, dbg=True)
        print(u'  标记 %d 处，标记后：' % n)
        pg._textmap = None
        for l in pg.extract_text_lines(x_tolerance=2, y_tolerance=4)[:6]:
            print(u'  |', l['text'][:120])
        print(u'\n  分数区（末几行）：')
        for l in pg.extract_text_lines(x_tolerance=2, y_tolerance=4)[-8:]:
            print(u'  |', l['text'][:120])
