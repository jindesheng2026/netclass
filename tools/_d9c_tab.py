# -*- coding: utf-8 -*-
"""台账：数学选择题里"指数/下标在抽取时退化成普通数字"（两类判据）"""
import os, re, sys, json, sqlite3, collections, csv
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
con = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
cur = con.cursor()
IMG = re.compile(r'【IMG:[^】]*】')
UNIT = ('cm', 'dm', 'mm', 'km', 'kg', 'ml', 'm3', 'm2', 'dm3', 'dm2', 'cm3', 'cm2', 't', 'g', 'l', 's')
SUP1 = re.compile(r'(?<![A-Za-z0-9.])[xynabcmptk]([0-9]{1,3})(?![0-9A-Za-z])')
SUP2 = re.compile(r'(?<![A-Za-z0-9.])[1-9]([0-9])(?=[a-zA-Z])')   # 52x / 23a
UNI = re.compile(r'[\u00b2\u00b3\u2074-\u2079]')

rows = cur.execute("SELECT q.id, q.resource_id, r.name, q.options, q.opts_bad FROM resources r JOIN questions q "
                   "ON q.resource_id=r.id WHERE q.qtype IN ('choice','multi') AND r.subject='数学'").fetchall()
print('初中数学选择题', len(rows))
out = []
for qid, rid, rname, opts, obad in rows:
    try:
        o = json.loads(opts or '[]')
    except Exception:
        o = []
    t_all = ' | '.join(x or '' for x in o)
    t_plain = ' | '.join(IMG.sub('', x or '') for x in o)
    found = []
    for x in o:
        t = IMG.sub('', x or '')
        for m in SUP1.finditer(t):
            v = m.group(0)
            if t[m.end():m.end() + 3].lower().startswith(UNIT):
                continue
            found.append(v)
        for m in SUP2.finditer(t):
            found.append(m.group(0))
    if not found:
        continue
    conf = '高' if UNI.search(t_all) else '中'   # 同题里已有 Unicode 上标 -> 说明这份文档就是上标，混用必错
    out.append({'qid': qid, 'rid': rid, 'que_name': (rname or '')[:40], 'hits': ','.join(found[:6]),
                'opts': t_plain[:100], 'uni_mix': '是' if UNI.search(t_all) else '否',
                'opts_bad': obad, 'conf': conf})
print('命中', len(out), '涉及卷', len(set(o['rid'] for o in out)))
print('置信分布', collections.Counter(o['conf'] for o in out))
cs = os.path.join(BASE, 'data', 'export', 'D9C_选项指数丢失台账_20261210.csv')
with open(cs, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['qid', 'rid', 'que_name', 'hits', 'opts', 'uni_mix', 'opts_bad', 'conf'])
    w.writeheader(); w.writerows(out)
print('台账', cs)
print('\n高置信样例 15：')
for o in [x for x in out if x['conf'] == '高'][:15]:
    print('  #%-9s rid=%-7s %-14s %s' % (o['qid'], o['rid'], o['hits'], o['opts'][:70]))
print('\n卷5909：')
for o in out:
    if o['rid'] == 5909:
        print(' ', o)
con.close()
