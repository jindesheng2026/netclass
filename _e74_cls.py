# -*- coding: utf-8 -*-
"""D437 step5: 候选分层（当前渲染出来的显示宽度）"""
import os
import re
import sys
import json
import collections
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as web

CAND = r"E:\jin\netclass\data\export\_d437_cand.jsonl"
OUT = r"E:\jin\netclass\data\export\_d437_cls.jsonl"
IMG_RE = re.compile(r'【IMG:([^】]+)】')

rows = [json.loads(l) for l in open(CAND, encoding='utf-8')]
print('候选', len(rows))


def disp_px(style, w, h):
    """从 style 推出上屏宽度（px），无法判定返回 None"""
    mw = re.search(r'width:\s*(\d+)px', style)
    mh = re.search(r'max-height:\s*([\d.]+)(em|px)', style)
    mh2 = re.search(r'height:\s*(\d+)px', style)
    if mw:
        return int(mw.group(1)), None
    if mh2:
        hh = int(mh2.group(1))
        return int(round(hh * w / float(h or 1))), hh
    if mh:
        v = float(mh.group(1))
        hh = v * 15 if mh.group(2) == 'em' else v
        return int(round(hh * w / float(h or 1))), int(round(hh))
    return None, None


cnt = collections.Counter()
out = open(OUT, 'w', encoding='utf-8')
by_sub = collections.Counter()
samples = []
with web.app.test_request_context('/'):
    for r in rows:
        field = r['field']
        html_all = web.render_q(r['text'], r['rid'], opt=(field == 'options'))
        # 找这条图对应的 img
        seg = None
        for m in re.finditer(r'<img[^>]*src="[^"]*/media/\d+/([^"]+)"[^>]*>', html_all):
            if m.group(1) == r['img']:
                seg = m.group(0)
                break
        style = ''
        if seg:
            sm = re.search(r'style="([^"]*)"', seg)
            style = sm.group(1) if sm else ''
            cls = re.search(r'class="q-img (\w+)"', seg)
            kind = cls.group(1) if cls else '?'
        else:
            kind = 'none'
        dw, dh = disp_px(style, r['w'], r['h'])
        r2 = dict(r)
        r2.update({'kind': kind, 'style': style, 'disp_w': dw, 'disp_h': dh})
        out.write(json.dumps(r2, ensure_ascii=False) + '\n')
        tag = 'small' if (dw is not None and dw < 240) else ('big' if dw else '?')
        cnt[(kind, tag)] += 1
        by_sub[r['subject']] += 1
        if dw is not None and dw < 240 and len(samples) < 12:
            samples.append(r2)
out.close()

print('\n分类：')
for k, v in cnt.most_common():
    print('  ', k, v)
print('\n学科：', by_sub.most_common(12))
print('\n小显示样本：')
for s in samples:
    print(' #%s %s %sx%s kind=%s disp=%spx style=%s' % (s['id'], s['subject'], s['w'], s['h'],
                                                       s['kind'], s['disp_w'], s['style'][:60]))
    print('   ', re.sub(r'\s+', ' ', s['text'])[:120])
