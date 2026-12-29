# -*- coding: utf-8 -*-
"""R07 重解析预演（不写库）：这些卷重新解析一遍，原来那 25 题会不会把选项抓回来。"""
import os, sys, re, json, sqlite3, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import parser
import review_fixers
from issue_scan import FILTERS, DB

def norm(s):
    return re.sub(u'[\\s\\u3000]', '', s or '')

c = sqlite3.connect(DB); c.row_factory = sqlite3.Row
rows = [dict(r) for r in c.execute(
    c.execute("SELECT judge_sql FROM issue_registry WHERE code='R07'").fetchone()[0]).fetchall()]
fn = FILTERS['py_r07_tail']
hits = [q for q in rows if fn(q.get('stem') or '', q.get('answer') or '', q.get('analysis') or '')]

# 只看「现在修不了、靠重解析可能救」的（等于检查页上没给出可写修正的那批）
need = []
for q in hits:
    cand = review_fixers.build('R07', dict(q))
    if cand['fields'].get('options'):
        continue
    need.append(q)
print('需要重解析的题：%d 条，涉及 %d 卷' % (len(need), len({q['resource_id'] for q in need})))

by_rid = {}
for q in need:
    by_rid.setdefault(q['resource_id'], []).append(q)

out = []
for rid, qs in sorted(by_rid.items()):
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    r = dict(r)
    t0 = time.time()
    try:
        status, newqs, msg, quality = parser.parse_resource(r)
    except Exception as e:
        print('卷 %d 解析异常：%s' % (rid, e))
        continue
    dt = time.time() - t0
    idx = {}
    for nq in newqs:
        idx.setdefault(norm(nq.get('stem'))[:22], nq)
    got = 0
    for q in qs:
        k = norm(q.get('stem'))[:22]
        nq = idx.get(k)
        o = None
        if nq:
            try:
                o = json.loads(nq.get('options') or '[]')
            except Exception:
                o = []
        ok = bool(o) and len([x for x in o if (x or '').strip()]) >= 2
        if ok:
            got += 1
        out.append({'rid': rid, 'qid': q['id'], '原题': norm(q.get('stem'))[:34],
                    '新解析找到': '是' if nq else '否', '新解析有选项': '是' if ok else '否',
                    '新选项': ' | '.join(o or [])[:80], 'status': status, '题数': len(newqs),
                    '秒': round(dt, 1)})
    print('卷 %d  %s  %d 题(原%d)  %.1fs  救回 %d/%d 题' % (
        rid, (r.get('name') or '')[:26], len(newqs), len(qs), dt, got, len(qs)))

import csv
p = os.path.join(ROOT, 'data', 'export', 'R07_重解析预演_20261211.csv')
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
print('救回合计 %d / %d' % (sum(1 for o in out if o['新解析有选项'] == '是'), len(out)))
print('->', p)
