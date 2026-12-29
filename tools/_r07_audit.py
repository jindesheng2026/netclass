# -*- coding: utf-8 -*-
"""R07 全量逐题审核：25 题逐条跑判据 + 页图定位 + 修正候选，产出 CSV 和汇总。"""
import os, sys, csv, json, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import sqlite3
import review_kit, review_fixers
from issue_scan import FILTERS, DB

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
reg = c.execute("SELECT judge_sql FROM issue_registry WHERE code='R07'").fetchone()
sql = reg['judge_sql']
rows = c.execute(sql).fetchall()
print('粗筛 %d 条' % len(rows))

fn = FILTERS['py_r07_tail']
hits = []
for r in rows:
    d = dict(r)
    if fn(d.get('stem') or '', d.get('answer') or '', d.get('analysis') or ''):
        hits.append(d)
print('精筛命中 %d 条' % len(hits))

out = []
for i, q in enumerate(hits, 1):
    rid = q['resource_id']
    name, subj, grade = review_kit.source_name(rid)
    cand = review_fixers.build('R07', q)
    t0 = time.time()
    try:
        loc = review_kit.locate(q)
    except Exception as e:
        loc = {'pages': [], 'total': 0, 'exact': False, 'err': str(e)}
    dt = time.time() - t0
    stem = (q.get('stem') or '').replace('\n', ' ')
    out.append({
        '序号': i, '题目ID': q['id'], '资源ID': rid, '卷名': name, '学科': subj, '年级': grade,
        '答案': q.get('answer') or '', '题干': stem[:150],
        '总页': loc.get('total'), '定位页': ','.join(map(str, loc.get('pages') or [])),
        '精确': '是' if loc.get('exact') else '否', '耗时s': round(dt, 1),
        '修正动作': '切出选项' if cand['fields'].get('options') else ('出池' if cand['fields'].get('pickable') == 0 else json.dumps(cand['fields'], ensure_ascii=False)),
        '把握': '有' if cand.get('safe') else '需人工', '说明': cand.get('note') or '',
    })
    print('%2d/%d #%s %s  页%s/%s %s  %.1fs  -> %s' % (
        i, len(hits), q['id'], (name or '')[:18], out[-1]['定位页'], out[-1]['总页'],
        out[-1]['精确'], dt, out[-1]['修正动作']))

path = os.path.join(ROOT, 'data', 'export', 'R07_逐题审核_20261211.csv')
with open(path, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)
print('已写 %s' % path)

cut = sum(1 for o in out if o['修正动作'] == '切出选项')
drop = sum(1 for o in out if o['修正动作'] == '出池')
exact = sum(1 for o in out if o['精确'] == '是')
print('汇总：切出选项 %d 条 / 出池 %d 条 / 页码精确定位 %d 条 / 共 %d 条' % (cut, drop, exact, len(out)))
