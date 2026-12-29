# -*- coding: utf-8 -*-
u"""A/B 两级判据验证：打印每个转换点上下文"""
import sys, collections, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
import pdfplumber
from textkit import _SUP_MAP, _SUB_MAP
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
p = c.execute('SELECT path FROM resources WHERE id=734502').fetchone()['path']
DIG = u'0123456789'
AFTER_OK = u'+-−=．，。)）、 \t'
cnt = collections.Counter()
with pdfplumber.open(p) as pdf:
    for pno, page in enumerate(pdf.pages[:4]):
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
            for i, x in enumerate(ln):
                if i == 0:
                    continue
                if not (x['text'] in DIG or x['text'] in 'abcdefghijklmnopqrstuvwxyz𝑥𝑦𝑧𝑚𝑛𝑎𝑏𝑐𝑝𝑞'):
                    continue
                prv = ln[i - 1]
                gap = x['x0'] - prv['x1']
                if not (-1 <= gap <= body * 0.35):
                    continue
                up = (base - x['bottom']) / body
                sz = x['size'] / body
                nxt = ln[i + 1]['text'] if i + 1 < len(ln) else u''
                grade = None
                if 0.50 <= sz <= 0.86 and 0.15 <= up <= 0.60:
                    grade = 'A'
                elif sz >= 0.95 and 0.06 <= up <= 0.35 and x['text'] in DIG and nxt in AFTER_OK:
                    grade = 'B'
                if grade is None:
                    continue
                if grade == 'A' and 0.30 < up <= 0.60 and False:
                    continue
                pre = ''.join(y['text'] for y in ln[max(0, i - 14):i])
                post = ''.join(y['text'] for y in ln[i + 1:i + 8])
                print(u'%s p%d %r sz%.2f up%.2f gap%.1f  %s[%s]%s' % (grade, pno + 1, x['text'], sz, up, gap, pre, _SUP_MAP.get(x['text'], x['text']), post))
                cnt[grade] += 1
print(u'\nA=', cnt['A'], u' B=', cnt['B'])
