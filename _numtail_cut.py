# -*- coding: utf-8 -*-
u"""题号后置：单题切分（切除吞进来的下一题），并把切不干净的做处置候选"""
import sqlite3, sys, re, json, argparse, collections, csv
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--vols', default='')      # 逗号分隔，只跑这些卷
ap.add_argument('--limit', type=int, default=0)
a = ap.parse_args()
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
CJK = re.compile(u'[\u4e00-\u9fff]')
# 下一题（真题干）的线索
CLUE_W = (u'？', u'（1）', u'(1)', u'请', u'求', u'计算', u'化简', u'下列', u'选择',
          u'判断', u'如图', u'填空', u'证明', u'写出', u'画出', u'《')
OPT = re.compile(u'[A-D]\\s*[．.、]\\s*\\S')

def has_clue(t):
    return any(w in t for w in CLUE_W) or bool(OPT.search(t))
ANSSTR = re.compile(u'^[\\d\\s、，,．.A-H]*[A-H][\\d\\s、，,．.A-H]*$')

def find_split(s):
    lines = s.split(u'\n')
    for i in range(1, len(lines)):
        m = re.match(u'^\\s*(\\d{1,3})\\s*[．.、]\\s*(\\S.*)', lines[i])
        if not m:
            continue
        if m.group(2)[:1].isdigit() or len(m.group(2).strip()) < 2:
            continue
        return i, u'\n'.join(lines[:i]), u'\n'.join(lines[i:])
    return None

c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
q = "SELECT q.id,q.resource_id,q.src_seq,q.qtype,q.stem,q.answer,q.has_answer,r.subject,r.name FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1"
rows = c.execute(q).fetchall()
if a.vols:
    keep = set(int(x) for x in a.vols.split(',') if x.strip())
    rows = [r for r in rows if r['resource_id'] in keep]
if a.limit:
    rows = rows[:a.limit]

stat = collections.Counter(); plan = []
for r in rows:
    s = r['stem'] or u''
    sp = find_split(IMG.sub(u'', s))
    if not sp:
        continue
    i, head, tail = sp
    t = IMG.sub(u'', tail)
    if ANSSTR.match(re.sub(u'\\s', u'', t)[:40]) or not has_clue(t[:120]):
        stat[u'不切(后段不像题/像答案)'] += 1
        plan.append((u'不切', r, head, tail)); continue
    h = IMG.sub(u'', head)
    hc = len(CJK.findall(re.sub(u'\\s', u'', h)))
    if hc < 6 and not has_clue(h):
        stat[u'出池(切后无题面)'] += 1
        plan.append((u'出池', r, head, tail)); continue
    if r['qtype'] == 'choice' and u'【IMG' not in head and u'答案' in tail[:8]:
        stat[u'不切(选项区)'] += 1
        plan.append((u'不切', r, head, tail)); continue
    stat[u'切'] += 1
    plan.append((u'切', r, head, tail))

print('候选卷 %d，题 %d' % (len(set(p[1]['resource_id'] for p in plan)), len(plan)))
for k, v in stat.most_common():
    print('  %-22s %6d' % (k, v))
print()
cut = [p for p in plan if p[0] == u'切']
for p in cut[:10]:
    print('--- q=%s rid=%s %s' % (p[1]['id'], p[1]['resource_id'], p[1]['subject']))
    print('  切后: %r' % re.sub(u'\n', u'|', p[2])[-90:])
    print('  切掉: %r' % re.sub(u'\n', u'|', p[3])[:70])
print()
out = [p for p in plan if p[0] == u'出池']
for p in out[:8]:
    print('--- 出池 q=%s rid=%s 题干=%r' % (p[1]['id'], p[1]['resource_id'], re.sub(u'\n', u'|', p[1]['stem'])[:70]))

csvp = r'data\export\题号后置_切分清单_20261212.csv'
with open(csvp, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow([u'处置', u'题ID', u'卷ID', u'学科', u'卷名', u'切后题干', u'切掉部分'])
    for p in plan:
        w.writerow([p[0], p[1]['id'], p[1]['resource_id'], p[1]['subject'], (p[1]['name'] or '')[:60],
                    re.sub(u'\n', u'|', p[2])[:300], re.sub(u'\n', u'|', p[3])[:300]])
print('\n清单 ->', csvp)

if not a.apply:
    print('（dry run）'); sys.exit(0)
now = '2026-12-12 12:00'
c.execute('CREATE TABLE IF NOT EXISTS _numtail_bak_20261212(qid INT, rid INT, payload TEXT, action TEXT, at TEXT)')
for p in plan:
    if p[0] == u'切':
        c.execute('INSERT OR REPLACE INTO _numtail_bak_20261212 VALUES(?,?,?,?,?)',
                  (p[1]['id'], p[1]['resource_id'], json.dumps(dict(p[1]), ensure_ascii=False), u'切', now))
        c.execute('UPDATE questions SET stem=? WHERE id=?', (p[2].rstrip(), p[1]['id']))
    elif p[0] == u'出池':
        c.execute('INSERT OR REPLACE INTO _numtail_bak_20261212 VALUES(?,?,?,?,?)',
                  (p[1]['id'], p[1]['resource_id'], json.dumps(dict(p[1]), ensure_ascii=False), u'出池', now))
        c.execute('UPDATE questions SET pickable=0 WHERE id=?', (p[1]['id'],))
c.commit()
print('已切 %d、出池 %d' % (stat[u'切'], stat[u'出池(切后无题面)']))
print('全库在池', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])

