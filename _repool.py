# -*- coding: utf-8 -*-
u"""精确回购：历史上被规则误出池、但题干完整且有答案的题，放回池子"""
import sqlite3, sys, re, json, argparse, csv, collections
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
CJK = re.compile(u'[\u4e00-\u9fff]')
DUMP = re.compile(u'^[\\d\\+\\-−×÷/^√()＝=．· ]+$')
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row

ids = set()
for r in c.execute('SELECT id FROM _pick_bak'):
    ids.add(r[0])
for r in c.execute('SELECT id FROM _r01_bak_20261211'):
    ids.add(r[0])
print('候选 id', len(ids))
rows = [r for r in c.execute('SELECT * FROM questions WHERE pickable=0') if r['id'] in ids]
print('其中仍在池外的', len(rows))

bad_flags = {}
try:
    for r in c.execute("SELECT qid, MAX(sev) s FROM quality_flags WHERE active=1 GROUP BY qid"):
        bad_flags[r['qid']] = r['s']
except Exception as e:
    print('quality_flags 读取失败', e)

def ok(q):
    s = q['stem'] or u''
    plain = re.sub(u'\\s', u'', IMG.sub(u'', s))
    if len(plain) < 10:
        return '题干太短'
    if u'\ufffd' in s:
        return '含乱码'
    if len(CJK.findall(plain)) < 3:
        return '几乎无中文'
    lines = [l for l in s.split(u'\n') if l.strip()]
    last = IMG.sub(u'', lines[-1]).strip() if lines else u''
    if last and len(last) <= 20 and DUMP.match(last):
        return '末行裸数字堆'
    if not (q['answer'] or u'').strip() and not q['has_answer']:
        return '无答案'
    if q['id'] in bad_flags:
        return '有病病害标记'
    return ''

stat = collections.Counter(); good = []
for q in rows:
    why = ok(q)
    stat[why or '可回购'] += 1
    if not why:
        good.append(q)
print()
for k, v in stat.most_common():
    print('  %-10s %6d' % (k or '可回购', v))
print()
for q in good[:12]:
    print('  q=%s rid=%s ans=%r %r' % (q['id'], q['resource_id'], (q['answer'] or '')[:14],
                                       re.sub('\n', '|', q['stem'])[:80]))
p = r'data\export\误出池回购清单_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f); w.writerow([u'题ID', u'卷ID', u'答案', u'题干'])
    for q in good:
        w.writerow([q['id'], q['resource_id'], (q['answer'] or '')[:40], re.sub('\n', '|', q['stem'])[:200]])
print('清单 ->', p, len(good), '条')
if not a.apply:
    print('（dry run）'); sys.exit(0)
now = '2026-12-12'
c.execute('CREATE TABLE IF NOT EXISTS _repool_bak_20261212(qid INT, payload TEXT, at TEXT)')
for q in good:
    c.execute('INSERT OR REPLACE INTO _repool_bak_20261212(qid,payload,at) VALUES(?,?,?)',
              (q['id'], json.dumps(dict(q), ensure_ascii=False), now))
    c.execute('UPDATE questions SET pickable=1 WHERE id=?', (q['id'],))
c.commit()
print('已回购 %d 条' % len(good))
print('全库在池', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
