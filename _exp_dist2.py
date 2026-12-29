# -*- coding: utf-8 -*-
u"""看同字号 up≈0.1 候选的上下文，判真伪"""
import sys, collections, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
import pdfplumber
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
p = c.execute('SELECT path FROM resources WHERE id=734502').fetchone()['path']
shown = 0
with pdfplumber.open(p) as pdf:
    for pno, page in enumerate(pdf.pages[:5]):
        chars = [x for x in page.chars if x['text']]
        body = collections.Counter(round(x['size'], 1) for x in chars).most_common(1)[0][0]
        chars.sort(key=lambda x: (round(x['top'] / (body * 0.45)), x['x0']))
        lines = []
        for x in chars:
            if lines and abs(x['top'] - lines[-1][0]['top']) <= body * 0.45:
                lines[-1].append(x)
            else:
                lines.append([x])
        for ln in lines:
            ln.sort(key=lambda x: x['x0'])
            big = [x for x in ln if x['size'] >= body * 0.86]
            if not big:
                continue
            base = max(x['bottom'] for x in big)
            txt = ''.join(x['text'] for x in ln)
            for i, x in enumerate(ln):
                if x['size'] >= body * 0.86:
                    continue
                up = (base - x['bottom']) / body
                if 0.0 < up < 0.25:
                    pre = ''.join(y['text'] for y in ln[max(0, i - 8):i])
                    post = ''.join(y['text'] for y in ln[i + 1:i + 6])
                    print(u'p%d %r sz%.2f up%.2f  ...%s[%s]%s...' % (pno + 1, x['text'], x['size'] / body, up, pre, x['text'], post))
                    shown += 1
                    if shown >= 18:
                        raise SystemExit
