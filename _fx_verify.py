# -*- coding: utf-8 -*-
u"""FX 抽样验收：从 _fx_bak 覆盖卷中随机抽 N 卷，前后半自动对照"""
import sqlite3, sys, json, random, re, collections
sys.stdout.reconfigure(encoding='utf-8')
N = 50
c = sqlite3.connect(r'data\app.db', timeout=300)
c.row_factory = sqlite3.Row
IMG = re.compile(u'【(?:IMG|FIG):[^】]+】')
CJK = re.compile(u'[\u4e00-\u9fff]')


def frag_ratio(stems):
    u"""末行像公式/图碎片的题占比"""
    if not stems:
        return 0.0
    bad = 0
    for s in stems:
        lines = [l for l in (s or u'').split(u'\n') if l.strip()]
        if not lines:
            continue
        last = IMG.sub(u'', lines[-1]).strip()
        if len(last) > 40:
            continue
        if not last:
            continue
        cj = len(CJK.findall(last))
        if cj / max(1, len(last)) < 0.35:
            bad += 1
    return 100.0 * bad / len(stems)


def norm(s):
    return re.sub(r'\s+', '', IMG.sub(u'', s or u''))[:200]


rids = [r[0] for r in c.execute("SELECT DISTINCT rid FROM _fx_bak_20261212").fetchall()]
print(u'覆盖卷数 %d' % len(rids))
random.seed(20261212)
sample = random.sample(rids, min(N, len(rids)))
rows_out = []
badvol = []
for rid in sample:
    old = {}
    for r in c.execute("SELECT qid, payload FROM _fx_bak_20261212 WHERE rid=? ORDER BY qid", (rid,)):
        p = json.loads(r['payload'])
        old[p['seq']] = p
    cur = {r['seq']: dict(r) for r in c.execute(
        "SELECT seq,stem,options,images,answer FROM questions WHERE resource_id=?", (rid,))}
    n_old, n_new = len(old), len(cur)
    o_stem = [old[k].get('stem') or u'' for k in old]
    n_stem = [cur[k].get('stem') or u'' for k in cur]
    empty_o = sum(1 for s in o_stem if len(norm(s)) < 8)
    empty_n = sum(1 for s in n_stem if len(norm(s)) < 8)
    def nopt(v):
        u"""options 是 JSON 数组字符串，按真实元素个数计"""
        try:
            lst = json.loads(v) if v else []
            return len(lst) if isinstance(lst, list) else 0
        except Exception:
            return 0 if not (v or u'').strip() else 1
    opt_o = sum(1 for k in old if nopt(old[k].get('options')))
    opt_n = sum(1 for k in cur if nopt(cur[k].get('options')))
    fr_o, fr_n = frag_ratio(o_stem), frag_ratio(n_stem)
    avg_o = sum(len(norm(s)) for s in o_stem) / max(1, len(o_stem))
    avg_n = sum(len(norm(s)) for s in n_stem) / max(1, len(n_stem))
    # 逐题比对：题干骤减（改后不到改前 60%）的题数
    shrink = 0
    for k in cur:
        if k not in old:
            continue
        a, b = len(norm(old[k].get('stem'))), len(norm(cur[k].get('stem')))
        if a >= 40 and b < a * 0.6:
            shrink += 1
    verdict = u'通过'
    if n_old != n_new:
        verdict = u'题数不一致'
    elif empty_n > empty_o + max(1, n_old // 10):
        verdict = u'空题干增多'
    elif opt_o > opt_n + max(1, n_old // 10):
        verdict = u'选项被清空'
    elif shrink > max(1, n_old // 5):
        verdict = u'题干骤减'
    if verdict != u'通过':
        badvol.append(rid)
    rows_out.append((rid, n_old, n_new, empty_o, empty_n, opt_o, opt_n,
                     round(fr_o, 1), round(fr_n, 1), round(avg_o, 1), round(avg_n, 1), shrink, verdict))

import csv, os
p = r'data\export\FX_抽样验收_50卷_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'卷ID', u'改前题数', u'改后题数', u'空题干前', u'空题干后', u'有选项前', u'有选项后',
                u'碎片率前%', u'碎片率后%', u'均长前', u'均长后', u'题干骤减题', u'判定'])
    for r in rows_out:
        w.writerow(r)
print(u'\n判定分布：')
print(collections.Counter(r[-1] for r in rows_out))
print(u'碎片率平均：改前 %.1f%% → 改后 %.1f%%' % (
    sum(r[7] for r in rows_out) / len(rows_out), sum(r[8] for r in rows_out) / len(rows_out)))
print(u'空题干合计：%d → %d；有选项合计：%d → %d' % (
    sum(r[3] for r in rows_out), sum(r[4] for r in rows_out),
    sum(r[5] for r in rows_out), sum(r[6] for r in rows_out)))
print(u'CSV -> %s' % p)
print(u'\n未通过卷：', badvol if badvol else u'无')
