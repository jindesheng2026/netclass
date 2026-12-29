# -*- coding: utf-8 -*-
"""吸附判据诊断：打印某卷某页所有候选碎片行与最近宿主的几何量，解释哪条判据卡住。
用法: python _absorb_diag.py <rid> <pageno 1-based>"""
import sys, re, os
sys.path.insert(0, r'E:\jin\netclass')
import db, pdfplumber, textkit

HAN = textkit._ABS_HAN
MATH = textkit._ABS_MATH
QNO = textkit._ABS_QNO
SUB = textkit._ABS_SUB


def main():
    rid = int(sys.argv[1])
    pno = int(sys.argv[2]) - 1
    res = db.q1('select path from resources where id=?', (rid,))
    path = res['path']
    if not os.path.isabs(path):
        path = os.path.join(r'E:\jin\netclass', path)
    pdf = pdfplumber.open(path)
    page = pdf.pages[pno]
    rows = []
    for r in page.extract_text_lines(x_tolerance=2, y_tolerance=4):
        t = (r['text'] or '').strip()
        if not t:
            continue
        rows.append({'t': t, 'top': r['top'], 'bot': r['bottom'], 'col': 0,
                     'x0': r.get('x0') or 0, 'x1': r.get('x1') or page.width, 'sw': page.width})
    print('页宽 %.0f 行数 %d' % (page.width, len(rows)))
    for R in rows:
        t = R['t']
        hh = HAN.search(t)
        fl = []
        if len(t) > 10:
            fl.append('len>10')
        if hh:
            fl.append('有汉字')
        if not MATH.search(t):
            fl.append('无数学字符')
        if QNO.match(t) or SUB.match(t):
            fl.append('题号行')
        w = R['x1'] - R['x0']
        if w >= 0.18 * page.width:
            fl.append('宽%.0f>=18%%' % w)
        cands = []
        for P in rows:
            if P is R:
                continue
            ph = P['bot'] - P['top']
            ctr = (R['top'] + R['bot']) / 2.0
            pc = (P['top'] + P['bot']) / 2.0
            d = abs(ctr - pc)
            xin = (R['x0'] >= P['x0'] - 2 and R['x1'] <= P['x1'] + 2)
            if xin and d <= 1.2 * ph:
                cands.append((d / ph, d, P))
        cands.sort(key=lambda z: z[0])
        tag = '碎片' if not hh else '正文'
        print('\n[%s] y=%.0f..%.0f x=%.0f..%.0f w=%.0f | %s | %s' % (
            tag, R['top'], R['bot'], R['x0'], R['x1'], w, t[:60], ','.join(fl) or '通过初筛'))
        for ratio, d, P in cands[:3]:
            print('    宿主 d/h=%.2f d=%.1f h=%.1f | %s' % (ratio, d, P['bot'] - P['top'], (P['t'] or '')[:50]))


main()
