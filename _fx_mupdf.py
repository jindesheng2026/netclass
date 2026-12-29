# -*- coding: utf-8 -*-
u"""PoC：用 pymupdf 的 block/span 坐标重建行，把公式图按 x 位置插入行内"""
import sys, os, sqlite3, re
sys.stdout.reconfigure(encoding='utf-8')
import pymupdf

MEDIA = r'E:\jin\netclass\data\media'


def build_page(page, rid, pno):
    d = page.get_text('dict')
    units = []
    for b in d['blocks']:
        if b['type'] == 1:
            units.append({'t': u'%s', 'bbox': b['bbox'], 'kind': 'img', 'y': (b['bbox'][1] + b['bbox'][3]) / 2.0})
            continue
        for ln in b.get('lines', []):
            for sp in ln.get('spans', []):
                t = re.sub(u'[\\s\\u3000]+', u' ', sp['text'] or u'')
                if not t.strip():
                    continue
                units.append({'t': t, 'bbox': sp['bbox'], 'kind': 'txt', 'y': (sp['bbox'][1] + sp['bbox'][3]) / 2.0,
                              'sz': sp['size']})
    units.sort(key=lambda u: (round(u['y'] / 4), u['bbox'][0]))
    # 聚行
    rows = []
    for u in units:
        h = (u['bbox'][3] - u['bbox'][1]) or 10
        if rows and abs(u['y'] - rows[-1]['y']) <= max(6.0, h * 0.62):
            rows[-1]['us'].append(u)
        else:
            rows.append({'y': u['y'], 'us': [u]})
    out = []
    idx = 0
    for r in rows:
        r['us'].sort(key=lambda u: u['bbox'][0])
        buf = u''
        last_x = None
        for u in r['us']:
            if u['kind'] == 'img':
                idx += 1
                fn = u'%s_p%d_x%d.png' % ('fx', pno + 1, idx)
                buf += u'【IMG:%s】' % fn
                last_x = u['bbox'][2]
                continue
            if last_x is not None and u['bbox'][0] - last_x > 6:
                buf += u' '
            buf += u['t']
            last_x = u['bbox'][2]
        t = re.sub(u' +', u' ', buf).strip()
        if t:
            out.append(t)
    return out


def dump(rid):
    c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
    r = c.execute('SELECT path,name,ext FROM resources WHERE id=?', (rid,)).fetchone()
    print(u'\n========== 卷 %d  %s' % (rid, r[1][:50]))
    doc = pymupdf.open(r[0])
    for pno in range(min(len(doc), 12)):
        for t in build_page(doc[pno], rid, pno):
            if len(t) >= 6:
                print(u'  p%-2d| %s' % (pno + 1, t[:110]))
    doc.close()


for rid in (743366,):
    dump(rid)
