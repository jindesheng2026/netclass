# -*- coding: utf-8 -*-
"""比较 D447 前后每张图的 style，给出变化统计与极端样例"""
import json
import re

off = json.load(open(r"E:\jin\netclass\data\_n08_off.json", encoding='utf-8'))
on = json.load(open(r"E:\jin\netclass\data\_n08_on.json", encoding='utf-8'))
PX = re.compile(r'(?:max-)?height:\s*([\d.]+)\s*(px|em)')

def hgt(style):
    for k, v in PX.findall(style or ''):
        pass
    m = PX.search(style or '')
    if not m:
        return None
    v = float(m.group(1))
    return v * 15 if m.group(2) == 'em' else v

changed_q = 0
changed_img = 0
worse = []      # 变小超过 40%
better = []     # 变小 40% 以上（本次想要的）
for qid, d in off.items():
    d2 = on.get(qid, {})
    for fn, s1 in d.items():
        s2 = d2.get(fn)
        if s2 is None or s1 == s2:
            continue
        changed_img += 1
        h1, h2 = hgt(s1), hgt(s2)
        if h1 and h2:
            if h2 < h1 * 0.6:
                if len(better) < 4000:
                    better.append((qid, fn, round(h1, 1), round(h2, 1)))
            elif h2 > h1 * 1.05:
                worse.append((qid, fn, round(h1, 1), round(h2, 1)))
    if qid in on and any(fn in d2 and s != d2[fn] for fn in d for s in [d[fn]]):
        changed_q += 1
print('题数', len(off), '图 style 变化', changed_img, '题变化', changed_q)
print('缩小>40% 的图', len(better), '样例', better[:12])
print('变大的图', len(worse), '样例', worse[:12])
json.dump({'better': better, 'worse': worse}, open(r"E:\jin\netclass\data\_n09_diff.json", 'w', encoding='utf-8'), ensure_ascii=False)
