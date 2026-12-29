# -*- coding: utf-8 -*-
u"""裁剪真实命中率：按卷去重抽样，统计 成图 / 退回整页 / 定位失败"""
import sqlite3, sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
import review_kit as rk

c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')
rows = c.execute("""SELECT q.id,q.resource_id,q.seq,q.src_seq,q.stem,q.qtype
 FROM questions q JOIN resources r ON r.id=q.resource_id WHERE q.pickable=1 AND q.src_seq>0""").fetchall()
short = [r for r in rows if len(re.sub(u'\\s', u'', IMG.sub(u'', r['stem'] or u''))) < 20]
print('短题干可锚定题 %d' % len(short))
vols = collections.OrderedDict()
for r in short:
    vols.setdefault(r['resource_id'], []).append(r)
pick = []
for rid, qs in list(vols.items())[:30]:
    pick.extend(qs[:4])
print('抽样 %d 题 / %d 卷' % (len(pick), len(set(x['resource_id'] for x in pick))))

stat = collections.Counter(); bad = []
for r in pick:
    fn = rk.render_crop(r['resource_id'], dict(r))
    box = rk.BOX_CACHE.get(r['id'])
    if fn:
        stat['成图'] += 1
    elif box is None:
        stat['退回整页(切不出/空白)'] += 1
        bad.append((r['id'], r['resource_id'], 'None'))
    else:
        stat['成图失败'] += 1
        bad.append((r['id'], r['resource_id'], 'render fail'))
print()
for k, v in stat.most_common():
    print('  %-14s %4d (%.0f%%)' % (k, v, 100.0 * v / len(pick)))
print()
for b in bad[:8]:
    print('  退回 q=%s rid=%s %s' % b)
