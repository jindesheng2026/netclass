# -*- coding: utf-8 -*-
u"""候选分布统计：紧邻前字符 + gap 小 + 无空格，统计 up/body、size/body、height/body"""
import sys, re, collections, sqlite3
sys.stdout.reconfigure(encoding='utf-8')
import pdfplumber

c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
vols = [734502, 735430]
buckets = collections.Counter()
samples = []
for rid in vols:
    p = c.execute('SELECT path FROM resources WHERE id=? AND ext LIKE ?', (rid, '%.pdf')).fetchone()
    if not p:
        continue
    with pdfplumber.open(p['path']) as pdf:
        for pno, page in enumerate(pdf.pages[:6]):
            chars = [x for x in page.chars if x['text']]
            if not chars:
                continue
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
                prev = None
                for x in ln:
                    if x['size'] >= body * 0.86 and abs(x['bottom'] - base) <= body * 0.12:
                        prev = x
                        continue
                    if prev is None:
                        continue
                    gap = x['x0'] - prev['x1']
                    if not (-1 <= gap <= body * 0.4):
                        continue
                    up = (base - x['bottom']) / body
                    sz = x['size'] / body
                    hh = (x['bottom'] - x['top']) / body
                    key = (round(sz, 2), round(up, 1))
                    buckets[key] += 1
                    if len(samples) < 40:
                        samples.append((rid, pno + 1, x['text'], round(sz, 2), round(up, 2), round(hh, 2), gap))
                    prev = x
print(u'候选总数', sum(buckets.values()))
print(u'%-8s %-8s %s' % ('size比', '上移比', '次数'))
for k, v in sorted(buckets.items(), key=lambda kv: -kv[1])[:22]:
    print(u'%-8s %-8s %d' % (k[0], k[1], v))
print(u'\n样本（卷/页/字符/size比/上移比/高比/gap）:')
for s in samples[:30]:
    print(u'  ', s)
