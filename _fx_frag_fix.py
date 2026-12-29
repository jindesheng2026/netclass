# -*- coding: utf-8 -*-
u"""公式碎片处置：末行是裸数字堆/孤立根号指数的题，题干缺公式、无法作答，出池

只处理两类（U+FFFD 与 ⊙ 孤立不在此列，留作源头 cmap 改造）：
  A 分式/根号数字堆：题干以「计算： ．」「化简： 」这类空式结尾，末行是纯数字堆
  B 根号指数孤立：末行只有 2/3 这类根号指数
"""
import sqlite3, sys, re, json, csv, argparse, datetime, collections
sys.stdout.reconfigure(encoding='utf-8')
ap = argparse.ArgumentParser()
ap.add_argument('--apply', action='store_true')
ap.add_argument('--sample', type=int, default=20)
a = ap.parse_args()
IMG = re.compile(u'【(?:IMG|FIG):[^】]+】')
CJK = re.compile(u'[\u4e00-\u9fff]')
DUMP = re.compile(u'^[\\d\\+\\-−×÷/^√()（）＝=．·²³| ]+$')
c = sqlite3.connect(r'data\app.db', timeout=300); c.row_factory = sqlite3.Row
rids = {r[0] for r in c.execute('SELECT DISTINCT rid FROM _fx_bak_20261212')}
rows = [r for r in c.execute("""SELECT q.id,q.resource_id,q.seq,q.stem,q.options FROM questions q
 WHERE q.pickable=1""") if r['resource_id'] in rids]
print('在池题', len(rows))

def klass(q):
    s = q['stem'] or u''
    lines = [l for l in s.split(u'\n') if l.strip()]
    if not lines:
        return None
    last = IMG.sub(u'', lines[-1]).strip()
    if not last or len(last) > 40:
        return None
    if len(CJK.findall(last)) / float(len(last)) >= 0.35:
        return None
    if re.match(u'^[\\d\\+\\-−×÷/^√()＝=．·²³| ]+$', last) and re.search(u'计算|化简|求值', s):
        return 'A'
    if last in (u'3', u'2', u'3 2', u'2 3'):
        return 'B'
    return None

pick = collections.defaultdict(list)
for r in rows:
    k = klass(r)
    if k:
        pick[k].append(r)
print('A 分式/根号数字堆 %d 条；B 根号指数孤立 %d 条' % (len(pick['A']), len(pick['B'])))
for k in ('A', 'B'):
    print('=== 抽样', k)
    for r in pick[k][:a.sample]:
        print('  q=%s rid=%s %r' % (r['id'], r['resource_id'], re.sub('\n', '|', r['stem'])[:120]))

out = pick['A']
p = r'data\export\公式碎片处置_20261212.csv'
with open(p, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow([u'题ID', u'卷ID', u'类', u'处置', u'题干'])
    for k in ('A', 'B'):
        for r in pick[k]:
            w.writerow([r['id'], r['resource_id'], k,
                        u'出池' if k == 'A' else u'仅记录（B 类有误判，不动）',
                        re.sub('\n', '|', r['stem'])[:200]])
print('清单 ->', p)
if not a.apply:
    print('（dry run）'); sys.exit(0)
now = datetime.datetime.now().isoformat(timespec='seconds')
bak = '_fx_frag_bak_20261212'
c.execute('CREATE TABLE IF NOT EXISTS %s(qid INT, rid INT, kind TEXT, payload TEXT, at TEXT)' % bak)
for r in pick['A']:
    c.execute('INSERT OR REPLACE INTO %s(qid,rid,kind,payload,at) VALUES(?,?,?,?,?)' % bak,
              (r['id'], r['resource_id'], 'A', json.dumps(dict(r), ensure_ascii=False), now))
    c.execute('UPDATE questions SET pickable=0 WHERE id=?', (r['id'],))
c.commit()
print('已出池 %d 题，备份 %s' % (len(out), bak))
print('全库在池:', c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])
