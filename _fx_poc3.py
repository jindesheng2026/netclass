# -*- coding: utf-8 -*-
u"""PoC3：公式图按 x 插入到所属行（两阶段：先聚文字行，再把图派进行内）"""
import sys, sqlite3, re
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf


def page_text(page, pno):
    d = page.get_text('dict')
    txt, imgs = [], []
    for b in d['blocks']:
        if b['type'] == 1:
            imgs.append(b['bbox'])
            continue
        for ln in b.get('lines', []):
            for sp in ln.get('spans', []):
                t = re.sub(u'[\\s\\u3000]+', u' ', sp['text'] or u'')
                if t.strip():
                    txt.append({'t': t, 'b': sp['bbox'], 'sz': sp['size']})
    txt.sort(key=lambda u: ((u['b'][1] + u['b'][3]) / 2.0, u['b'][0]))
    rows = []
    for u in txt:
        cy = (u['b'][1] + u['b'][3]) / 2.0
        h = (u['b'][3] - u['b'][1]) or 10
        if rows and abs(cy - rows[-1]['cy']) <= max(6.0, h * 0.62):
            rows[-1]['u'].append(u)
            n = len(rows[-1]['u'])
            rows[-1]['cy'] = (rows[-1]['cy'] * (n - 1) + cy) / n
        else:
            rows.append({'cy': cy, 'u': [u]})
    for r in rows:
        r['x0'] = min(u['b'][0] for u in r['u'])
        r['x1'] = max(u['b'][2] for u in r['u'])
        r['h'] = max((u['b'][3] - u['b'][1]) for u in r['u'])
    # 把图派进行
    for k, ib in enumerate(imgs, 1):
        fcy = (ib[1] + ib[3]) / 2.0
        fx = (ib[0] + ib[2]) / 2.0
        cand = None
        best = 1e9
        for r in rows:
            if fx < r['x0'] - 3 or fx > r['x1'] + 3:
                continue
            dy = abs(fcy - r['cy'])
            if dy < best and dy <= max(10.0, r['h'] * 1.7):
                best = dy
                cand = r
        if cand is not None:
            cand['u'].append({'t': u'【IMG:fx_p%d_%d.png】' % (pno + 1, k), 'b': ib, 'sz': 10, 'img': True})
    out = []
    for r in rows:
        r['u'].sort(key=lambda u: u['b'][0])
        buf, last = u'', None
        for u in r['u']:
            if last is not None and u['b'][0] - last > 5 and not u.get('img'):
                buf += u' '
            buf += u['t']
            last = u['b'][2]
        t = re.sub(u' +', u' ', buf).strip()
        if t:
            out.append(t)
    return out


def show(rid, pages=(1, 2, 3, 9, 10)):
    c = sqlite3.connect(r'data\app.db', timeout=60)
    r = c.execute('SELECT path,name FROM resources WHERE id=?', (rid,)).fetchone()
    print(u'\n===== 卷 %d  %s' % (rid, r[1][:46]))
    doc = pymupdf.open(r[0])
    for pno in range(min(len(doc), max(pages))):
        if pno + 1 not in pages:
            continue
        for t in page_text(doc[pno], pno):
            if len(t) > 8:
                print(u' p%-2d| %s' % (pno + 1, t[:104]))
    doc.close()


show(743366)
