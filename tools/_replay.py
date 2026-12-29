# -*- coding: utf-8 -*-
"""回放：给定卷号列表，跑一遍解析（不写库），输出题数与对照分数"""
import sys, os, csv, time, json, re
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import db, parser
tag = sys.argv[1] if len(sys.argv) > 1 else 'base'
src = r'E:\jin\netclass\data\export\R10_重解析对齐预演_20261211.csv'
rids = [int(r['rid']) for r in csv.DictReader(open(src, encoding='utf-8-sig'))]
out = []
for rid in rids:
    r = db.q1('SELECT * FROM resources WHERE id=?', (rid,))
    if not r:
        continue
    t0 = time.time()
    res = parser.parse_resource(dict(r))
    qs, msg = res[1], res[2]
    quality = res[3] if len(res) > 3 else None
    bad = re.search(r'（(\d+)/(\d+) 题对不上）', msg or '')
    out.append(dict(rid=rid, n=len(qs), quality=quality,
                    bad=('(%s/%s)' % (bad.group(1), bad.group(2))) if bad else '',
                    secs=round(time.time() - t0, 1)))
    print('  %-6s n=%-3d q=%-4s %-8s %s' % (rid, len(qs), quality, out[-1]['bad'], (r['name'] or '')[:30]))
f = os.path.join(r'E:\jin\netclass\data\export', 'R11_解析回放_%s_20261211.csv' % tag)
with open(f, 'w', encoding='utf-8-sig', newline='') as fp:
    w = csv.DictWriter(fp, fieldnames=['rid', 'n', 'quality', 'bad', 'secs'])
    w.writeheader()
    w.writerows(out)
print('写出', f)
q = [x['quality'] for x in out if x['quality'] is not None]
print('平均质量', round(sum(q) / max(len(q), 1), 1), ' 低分卷(<=60)', sum(1 for x in q if x <= 60))
