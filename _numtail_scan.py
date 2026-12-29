# -*- coding: utf-8 -*-
u"""题号后置/吞题检测：题干中夹着下一题题号（行首「N．」）的题与卷"""
import sqlite3, sys, re, collections, csv
sys.stdout.reconfigure(encoding='utf-8')
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
# 行首题号：行中间或末尾出现「12．」这种，且不是小问（1）（2）
NUM = re.compile(u'(?m)^\\s*(\\d{1,3})\\s*[．.、]\\s*[^\\s（(]')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.src_seq,q.stem,r.subject,r.grade
 FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1""").fetchall()
print('在池题', len(rows))
hit = []
vols = collections.Counter()
for r in rows:
    s = IMG.sub(u'', r['stem'] or u'')
    lines = [l for l in s.split(u'\n') if l.strip()]
    if len(lines) < 2:
        continue
    # 第二行起出现题号，且不是本题 src_seq 的题号
    for i, l in enumerate(lines[1:], 1):
        m = re.match(u'^\\s*(\\d{1,3})\\s*[．.、]\\s*(\\S.*)', l)
        if not m:
            continue
        n = int(m.group(1))
        rest = m.group(2).strip()
        if rest[:1].isdigit():       # 「2.4×3＝」这类小数，不是题号
            continue
        if r['src_seq'] and n == int(r['src_seq']):
            continue
        if len(rest) < 2:
            continue
        hit.append((r['id'], r['resource_id'], i, n, l[:60], r['stem'][:70]))
        vols[r['resource_id']] += 1
        break
print('命中题 %d，卷 %d' % (len(hit), len(vols)))
print('题数最多的卷:')
for rid, n in vols.most_common(8):
    nm = c.execute('SELECT name FROM resources WHERE id=?', (rid,)).fetchone()
    print('  卷%s %d 题 %s' % (rid, n, (nm['name'] if nm else '')[:50]))
print()
for h in hit[:12]:
    print('  q=%s rid=%s 行%d 题号%s %r | 题干头 %r' % (h[0], h[1], h[2], h[3], h[4], h[5]))
p = r'data\export\题号后置_候选卷_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow([u'卷ID', u'命中题数'])
    for rid, n in vols.most_common():
        w.writerow([rid, n])
print('清单 ->', p)
