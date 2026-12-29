# -*- coding: utf-8 -*-
r"""stage2_opt.py —— 选项数异常分布与样本"""
import sqlite3, json, collections

DB = r'E:\jin\netclass\data\app.db'
c = sqlite3.connect(DB)
BLOCKED = {rid for (rid,) in c.execute("select rid from pool_block where coalesce(active,1)=1")}
res = {rid: (s or '', g or '') for rid, s, g in c.execute("select id, subject, grade from resources")}

dist = collections.Counter()      # (选项数, qtype) -> 题数
samples = collections.defaultdict(list)
subj = collections.Counter()
for qid, rid, seq, qt, stem, opts, ans, ana in c.execute(
        "select id, resource_id, seq, qtype, stem, options, answer, analysis from questions where pickable=1"):
    if rid in BLOCKED:
        continue
    try:
        olist = json.loads(opts or '[]')
    except Exception:
        olist = []
    ne = [str(x) for x in olist if str(x).strip()]
    if not (2 <= len(ne) <= 5):
        dist[(len(ne), qt)] += 1
        subj[res.get(rid, ('?', ''))[0]] += 1
        k = (len(ne), qt)
        if len(samples[k]) < 2:
            samples[k].append((qid, rid, seq, (stem or '')[:80].replace('\n', ' '), ne[:6]))

print('=== 分布（选项数, 题型）===')
for k, n in dist.most_common(20):
    print('  %-14s %5d' % (str(k), n))
    for s in samples[k]:
        print('      #%d 卷%d seq%d | %s' % s[:4])
        print('         opts=%s' % s[4])
print('\n=== 学科分布 ===')
for k, n in subj.most_common():
    print('  %-6s %5d' % (k, n))
c.close()
