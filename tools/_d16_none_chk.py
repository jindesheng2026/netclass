# -*- coding: utf-8 -*-
"""抽 15 卷「没找到答案区」的卷，看原文到底有没有答案区"""
import os, json, glob, re, sys
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
import textkit, db
D = r'E:\jin\netclass\data\export\_trace_q7'
K = re.compile(u'参考答案|答案与解析|答案：|【答案】|答案 解析|参考答案及解析')
none = []
for fp in glob.glob(os.path.join(D, '*.json')):
    if os.path.basename(fp).startswith('_'):
        continue
    try:
        r = json.load(open(fp, encoding='utf-8'))
    except Exception:
        continue
    if (r.get('nq') or 0) and not (r.get('nans') or 0) and (r.get('ans') or {}).get('start_line') is None:
        none.append(r)
none.sort(key=lambda x: -(x.get('nq') or 0))
print('None 卷 %d' % len(none))
ok = 0
for r in none[:15]:
    row = db.q1('SELECT path, ext FROM resources WHERE id=?', (r['rid'],))
    if not row:
        continue
    p, ext = row['path'], row['ext']
    try:
        lines, imgs = textkit.extract_text_lines(p)
    except Exception as e:
        print('rid=%s 抽取失败 %s' % (r['rid'], e)); continue
    hit = [i for i, l in enumerate(lines) if K.search(l)]
    ratio = len(hit) / max(len(lines), 1)
    print('rid=%-7s 题%3d 行%4d 命中%d 位置%s  %s' % (r['rid'], r.get('nq') or 0, len(lines), len(hit),
          (hit[:3], len(lines)), (r.get('name') or '')[:34]))
    if hit:
        ok += 1
        print('    样例: %s' % lines[hit[0]][:80])
print('抽样 15 卷中，原文确实含答案标记的 %d 卷' % ok)
