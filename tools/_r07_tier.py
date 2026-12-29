# -*- coding: utf-8 -*-
"""按题干形态给 R07 的 25 题分档，并渲染代表页图供人眼判断选项是否为图。"""
import os, sys, re, json, sqlite3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import review_kit, review_fixers
from issue_scan import FILTERS, DB

OPT_LBL = re.compile(u'(?<![A-Za-z])[A-D][．.、)][^A-D]{2,60}')
BARE = re.compile(u'\\b[A-D][．.、]\\s*(?=[A-D]|$)')

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute(
    c.execute("SELECT judge_sql FROM issue_registry WHERE code='R07'").fetchone()[0]).fetchall()]
fn = FILTERS['py_r07_tail']
hits = [q for q in rows if fn(q.get('stem') or '', q.get('answer') or '', q.get('analysis') or '')]

tiers = {'切出选项': [], '选项是空标签(图)': [], '题干吞下一题': [], '无选项标签': []}
for q in hits:
    s = q.get('stem') or ''
    cand = review_fixers.build('R07', q)
    if cand['fields'].get('options'):
        tiers['切出选项'].append(q['id'])
    elif BARE.search(s) and '【IMG:' in s:
        tiers['选项是空标签(图)'].append(q['id'])
    elif '题型' in s or re.search(u'(?<![0-9])[0-9]{1,2}．[^0-9]{0,30}（\\s*）', s[20:]):
        tiers['题干吞下一题'].append(q['id'])
    else:
        tiers['无选项标签'].append(q['id'])

for k, v in tiers.items():
    print('%s: %d 条 %s' % (k, len(v), v))

# 渲染三个代表页
picks = []
for want in ('1562580', '1575658', '2097139', '2097518'):
    for q in hits:
        if str(q['id']) == want:
            picks.append(q)
for q in picks:
    loc = review_kit.locate(q)
    pg = (loc['pages'] or [1])[0]
    fnm = review_kit.render_page(q['resource_id'], pg, dpi=150)
    print('render #%s rid=%s p%d -> %s' % (q['id'], q['resource_id'], pg, fnm))
