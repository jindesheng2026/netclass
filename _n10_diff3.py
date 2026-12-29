# -*- coding: utf-8 -*-
"""D447 前后对比（正确处理 min(a,b) 尺寸）"""
import json
import re

off = json.load(open(r"E:\jin\netclass\data\_n08_off.json", encoding='utf-8'))
on = json.load(open(r"E:\jin\netclass\data\_n08_on2.json", encoding='utf-8'))
NUM = re.compile(r'([\d.]+)\s*(px|em)')
MIN = re.compile(r'min\(\s*([\d.]+)\s*(px|em)\s*,\s*([\d.]+)\s*(px|em)\s*\)')


def to_px(v, u):
    return v * 15.0 if u == 'em' else v


def hgt(style):
    s = style or ''
    best = None
    for m in MIN.finditer(s):
        a = to_px(float(m.group(1)), m.group(2))
        b = to_px(float(m.group(3)), m.group(4))
        best = min(a, b) if best is None else min(best, a, b)
    s2 = MIN.sub('', s)
    m = re.search(r'(?:max-)?height:\s*([\d.]+)\s*(px|em)', s2)
    if m:
        v = to_px(float(m.group(1)), m.group(2))
        best = v if best is None else min(best, v)
    return best


rows = []
for qid, d in off.items():
    d2 = on.get(qid, {})
    for fn, s1 in d.items():
        s2 = d2.get(fn)
        if s2 is None or s1 == s2:
            continue
        rows.append((qid, fn, hgt(s1), hgt(s2), s1, s2))

rows_h = [r for r in rows if r[2] and r[3]]
print('style 变化图', len(rows), '可比高度', len(rows_h))
shrink = [r for r in rows_h if r[3] < r[2] * 0.8]
grow = [r for r in rows_h if r[3] > r[2] * 1.2]
same = [r for r in rows_h if not (r[3] < r[2] * 0.8) and not (r[3] > r[2] * 1.2)]
print('明显缩小(<80%)', len(shrink), ' 放大(>120%)', len(grow), ' 微变', len(same))
print('\n--- 缩小最多的 20 例 ---')
for r in sorted(shrink, key=lambda x: x[3] - x[2])[:20]:
    print(r[0], r[1], '%.0f -> %.0f' % (r[2], r[3]))
print('\n--- 放大最多的 10 例 ---')
for r in sorted(grow, key=lambda x: x[3] - x[2])[-10:]:
    print(r[0], r[1], '%.0f -> %.0f' % (r[2], r[3]))
print('\n缩小分布：')
band = {}
for r in shrink:
    k = '%d~%d' % (int(r[2] // 50) * 50, int(r[2] // 50) * 50 + 50)
    band[k] = band.get(k, 0) + 1
print(sorted(band.items(), key=lambda x: -x[1]))
print('\n放大分布：')
band = {}
for r in grow:
    k = '%d~%d' % (int(r[3] // 10) * 10, int(r[3] // 10) * 10 + 10)
    band[k] = band.get(k, 0) + 1
print(sorted(band.items(), key=lambda x: -x[1]))
print('\n涉及题数', len({r[0] for r in rows}), '缩小题', len({r[0] for r in shrink}))

