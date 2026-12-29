# -*- coding: utf-8 -*-
"""D437 step11: 全量复核（12,211 条候选实际生效数 + 老案例回归）"""
import os
import re
import sys
import json
import collections
sys.path.insert(0, r"E:\jin\netclass")
os.chdir(r"E:\jin\netclass")
import app as web

rows = json.load(open(r"E:\jin\netclass\data\export\_d437_plan2.json", encoding='utf-8'))
print('候选', len(rows))

new_re = re.compile(r'display:block;width:(\d+)px;height:auto;max-height:none;max-width:100%;margin:6px 0')
stat = collections.Counter()
out = open(r"E:\jin\netclass\data\export\_d437_apply.jsonl", 'w', encoding='utf-8')
with web.app.test_request_context('/'):
    for i, r in enumerate(rows):
        html = web.render_q(r['text'], r['rid'])
        seg = None
        for m in re.finditer(r'<img[^>]*src="[^"]*/media/\d+/([^"]+)"[^>]*>', html):
            if m.group(1) == r['img']:
                seg = m.group(0)
                break
        nm = new_re.search(seg or '')
        old_w = r['disp_w'] or 0
        if nm:
            nw = int(nm.group(1))
            stat['生效'] += 1
            stat['width_%d' % nw] += 1
            stat['放大'] += 1 if nw > old_w else 0
        else:
            stat['未生效'] += 1
            if 'q-img fig' in (seg or ''):
                stat['未生效-fig'] += 1
        out.write(json.dumps({'id': r['id'], 'rid': r['rid'], 'img': r['img'], 'w': r['w'], 'h': r['h'],
                              'sat': web._img_color(r['rid'], r['img']),
                              'ink': web._img_ink(r['rid'], r['img'])[1],
                              'old_w': old_w, 'new_w': int(nm.group(1)) if nm else None,
                              'html': seg or ''}, ensure_ascii=False) + '\n')
        if i % 2000 == 0:
            print('  ...', i, flush=True)
out.close()
print('\n', stat.most_common(10))

# 老案例回归：这些题目的图不能被新档接管（新档只在 110~340px 小图上生效）
case_ids = [13577, 1261491, 1696739, 1254155, 1737078, 1239951, 1295224, 1273582,
            1288762, 1260369, 1294143, 1077116, 1253397, 1724363, 1696740]
print('\n老案例（q-img 样式首段）：')
with web.app.test_request_context('/'):
    for qid in case_ids:
        q = web.db.q1('select id,resource_id,stem,options from questions where id=?', (qid,))
        if not q:
            print('  #%s 不存在' % qid)
            continue
        h = web.render_q(q['stem'], q['resource_id'])
        sty = re.findall(r'style="([^"]*)"', h)[:2]
        cls = re.findall(r'class="q-img (\w+)"', h)[:2]
        newhit = bool(new_re.search(h))
        print('  #%s new=%s %s %s' % (qid, newhit, cls, [s[:40] for s in sty]))
