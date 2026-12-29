# -*- coding: utf-8 -*-
u"""题号后置细分：答案残片 / 可切吞题 / 卷头说明 / 整卷顺序乱"""
import sqlite3, sys, re, collections, csv
sys.stdout.reconfigure(encoding='utf-8')
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
CJK = re.compile(u'[\u4e00-\u9fff]')
ANSSTR = re.compile(u'^(?:[\\d\\s、，,．.]*[A-H][\\d\\s、，,．.A-H]*)')
c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.src_seq,q.stem,q.answer,r.subject
 FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1""").fetchall()

def find_split(s):
    lines = s.split(u'\n')
    for i in range(1, len(lines)):
        l = lines[i]
        m = re.match(u'^\\s*(\\d{1,3})\\s*[．.、]\\s*(\\S.*)', l)
        if not m:
            continue
        if m.group(2)[:1].isdigit():
            continue
        if len(m.group(2).strip()) < 2:
            continue
        return i, int(m.group(1)), u'\n'.join(lines[:i]), u'\n'.join(lines[i:])
    return None

kinds = collections.Counter(); volhit = collections.Counter(); rec = []
for r in rows:
    s = r['stem'] or u''
    sp = find_split(IMG.sub(u'', s))
    if not sp:
        continue
    i, n, head, tail = sp
    volhit[r['resource_id']] += 1
    h = IMG.sub(u'', head); t = IMG.sub(u'', tail)
    hc = len(CJK.findall(re.sub(u'\\s', u'', h)))
    # 答案串：tail 前 30 字里大半是「数字+字母」组合
    t30 = re.sub(u'\\s', u'', t)[:30]
    letters = len(re.findall(u'[A-H]', t30)); digits = len(re.findall(u'\\d', t30))
    if letters >= 3 and letters + digits >= len(t30) * 0.6:
        k = u'答案残片'
    elif u'答题前' in t[:12] or u'务必将' in t[:16] or u'考试时间' in t[:12]:
        k = u'卷头说明'
    elif hc < 8:
        k = u'切后无题面'
    elif i <= 2 and hc < 20:
        k = u'疑似切坏'
    else:
        k = u'可切吞题'
    kinds[k] += 1
    rec.append((k, r['id'], r['resource_id'], hc, tail[:90], s[:60]))

print('分类:')
for k, v in kinds.most_common():
    print('  %-8s %6d' % (k, v))
vc = collections.Counter()
for rid, n in volhit.items():
    vc[min(n, 4)] += 1
print('\n卷内命中题数分布：1题=%d 2题=%d 3题=%d 4题+=%d' % (vc[1], vc[2], vc[3], vc[4]))
print()
for k in (u'可切吞题', u'答案残片'):
    print('---', k)
    for x in [y for y in rec if y[0] == k][:6]:
        print('  q=%s rid=%s head%d | tail=%r' % (x[1], x[2], x[3], x[4][:60]))
p = r'data\export\题号后置_分类_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow([u'类型', u'题ID', u'卷ID', u'题号前中文字数', u'题号后内容', u'原题干头'])
    for x in rec:
        w.writerow(x)
print('\n清单 ->', p, len(rec))
