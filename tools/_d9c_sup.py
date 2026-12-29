# -*- coding: utf-8 -*-
"""扫描：数学选择题里"指数上标丢失"（x2 / a3 / 52x / 25 这类）"""
import os, re, sys, json, sqlite3, collections
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
IMG = re.compile(r'【IMG:[^】]*】')
# 字母后紧跟 1~2 位数字（x2、y12），或数字+数字紧跟字母（52x）
SUP1 = re.compile(r'(?<![A-Za-z0-9])[a-zA-Z]([0-9]{1,2})(?![0-9])')
SUP2 = re.compile(r'(?<![A-Za-z0-9])[1-9]([0-9])(?=[a-zA-Z])')
rows = cur.execute("SELECT q.id, q.resource_id, q.qtype, q.options, q.stem, r.subject FROM resources r "
                   "JOIN questions q ON q.resource_id=r.id WHERE q.qtype IN ('choice','multi') AND r.subject='数学'").fetchall()
print('数学选择题', len(rows))
hit = []
rids = collections.Counter()
for qid, rid, qt, opts, stem, subj in rows:
    try:
        o = json.loads(opts or '[]')
    except Exception:
        o = []
    txt = ' | '.join(IMG.sub('', x or '') for x in o)
    t2 = IMG.sub('', stem or '')
    # 排除"共N题""第N步"等
    cand = []
    for m in SUP1.finditer(txt):
        cand.append(m.group(0))
    for m in SUP2.finditer(txt):
        cand.append(m.group(0))
    if cand:
        hit.append((qid, rid, cand[:6], txt[:70]))
        rids[rid] += 1
print('命中题数', len(hit), '涉及卷', len(rids))
print('卷 TOP10', rids.most_common(10))
print('\n样例 20：')
for h in hit[:20]:
    print('  #%-9s rid=%-6s %-30s %s' % (h[0], h[1], ','.join(h[2]), h[3]))
print('\n本题四题：')
for qid in (990085, 990088, 990090, 990093):
    print(' ', [h for h in hit if h[0] == qid])
con.close()
