# -*- coding: utf-8 -*-
"""定 30 卷 OCR 试点名单：真扫描件优先，弱文本层试卷补足"""
import json, os, re

ROOT = r'E:\jin\netclass'
d = json.load(open(os.path.join(ROOT, 'data', 'export', '数学扫描件_全库.json'), encoding='utf-8'))

def bad(x):
    n = (x['name'] or '')
    if re.search(r'答题卡|答题卷', n):
        return True
    if x['pages'] > 32:          # 整书/合集，不是单卷试卷
        return True
    return False

seen, picks = set(), []
for x in d['scan']:
    k = os.path.basename(x['path']).lower()
    if k in seen or bad(x):
        continue
    seen.add(k)
    x['tier'] = 'scan'
    picks.append(x)

for x in d['weak']:
    if len(picks) >= 30:
        break
    k = os.path.basename(x['path']).lower()
    if k in seen or bad(x) or x['st'] != 'noanswer':
        continue
    if x['pages'] < 5:
        continue
    seen.add(k)
    x['tier'] = 'weak'
    picks.append(x)

picks = picks[:30]
print('选中', len(picks), '（scan %d / weak %d）' % (
    sum(1 for p in picks if p['tier'] == 'scan'), sum(1 for p in picks if p['tier'] == 'weak')))
tot = 0
for i, p in enumerate(picks, 1):
    tot += p['pages']
    print('%2d. 卷%-7s %-6s %2d页 per=%-4s %-8s %s' % (
        i, p['id'], p['grade'] or '-', p['pages'], p['per'], p['st'], (p['name'] or '')[:46]))
print('总页数', tot, '预计 %.0f 分钟' % (tot * 9 / 60))
fn = os.path.join(ROOT, 'data', 'export', 'ocr试点_30卷名单.json')
json.dump(picks, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('→', fn)
