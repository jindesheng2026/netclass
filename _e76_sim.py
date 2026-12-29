# -*- coding: utf-8 -*-
"""D437 step7: 模拟新判据影响面（如图 + 小图按插图 2x 显示）"""
import os
import sys
import json
import collections
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as web

rows = json.load(open(r"E:\jin\netclass\data\export\_d437_ink.json", encoding='utf-8'))
print('候选', len(rows))

def wmf_sib(r):
    p = os.path.join(web.config.MEDIA_DIR, str(r['rid']), os.path.splitext(r['img'])[0] + '.wmf')
    return os.path.exists(p)

hit, old_wh, new_wh = [], collections.Counter(), collections.Counter()
for r in rows:
    r['wmf'] = wmf_sib(r)
    if r['field'] == 'options' or r['kind'] == 'none':
        continue
    if r['wmf']:
        continue
    if not (110 <= r['w'] <= 340 and 50 <= r['h'] <= 130 and r['h'] / float(r['w']) >= 0.30):
        continue
    nw = int(min(360, max(240, round(r['w'] * 2.0))))
    r['new_w'] = nw
    hit.append(r)
    old_wh[(r['kind'], r['disp_w'] or 0)] += 1
    new_wh[nw] += 1

print('命中新判据 %d 条 / %d 题' % (len(hit), len({x['id'] for x in hit})))
print('其中 wmf 兄弟图（已排除）', sum(1 for r in rows if r.get('wmf')))
print('\n原显示宽分布：')
for k, v in sorted(old_wh.items(), key=lambda x: -x[1])[:12]:
    print('  ', k, v)
print('\n新显示宽分布：')
for k, v in sorted(new_wh.items(), key=lambda x: -x[1])[:12]:
    print('  ', k, v)

print('\n按 kind 变化：')
c = collections.Counter((r['kind'], '放大' if (r['disp_w'] or 0) < r['new_w'] else '持平/缩小') for r in hit)
for k, v in c.items():
    print('  ', k, v)

print('\n样张清单（前 10，含当前显示宽）：')
for r in hit[:10]:
    print(' #%s %s %dx%d %s 现%s→新%s  %s' % (r['id'], r['kind'], r['w'], r['h'], r['img'],
                                            r['disp_w'], r['new_w'], r['text'][:40].replace('\n', ' ')))
json.dump(hit, open(r"E:\jin\netclass\data\export\_d437_plan.json", 'w', encoding='utf-8'), ensure_ascii=False)
print('\nnone 样本：')
for r in [x for x in rows if x['kind'] == 'none'][:5]:
    print(' #%s %s %s' % (r['id'], r['img'], r['style'][:50]))
