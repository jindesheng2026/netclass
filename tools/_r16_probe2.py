# -*- coding: utf-8 -*-
u"""R16 细化：按题型分别看回补可靠性"""
import sqlite3, re, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(r'E:\jin\netclass\data\app.db', timeout=60)
c.row_factory = sqlite3.Row

NUMTAIL = re.compile(u'故答案为\\s*[：:]?\\s*([^\\s，,。；;：:]{1,20})|正确答案(?:是|为)?\\s*[：:]?\\s*([^\\s，,。；;：:]{1,20})|故选\\s*[：:]?\\s*([A-D])')
rows = c.execute("SELECT id,resource_id,qtype,answer,analysis FROM questions "
                 "WHERE pickable=1 AND has_answer=0 AND analysis IS NOT NULL AND LENGTH(analysis)>6").fetchall()
stat = collections.Counter()
by_type = collections.defaultdict(list)
for r in rows:
    m = NUMTAIL.search(r['analysis'] or u'')
    if not m:
        continue
    v = next((g for g in m.groups() if g), u'').strip().strip(u'．。.')
    if not v:
        continue
    t = r['qtype']
    okv = False
    if t == 'choice':
        okv = bool(re.fullmatch(u'[A-D]', v))
    elif t == 'judge':
        okv = v in (u'对', u'错', u'正确', u'错误', u'√', u'×')
    elif t == 'fill':
        okv = len(v) <= 12 and not re.search(u'[（）()【】、，,；;：:]', v)
    if okv:
        stat[t] += 1
        by_type[t].append((r, v))

for t, n in stat.most_common():
    print(u'%s 可回补 %d' % (t, n))
print()
for t in ('choice', 'judge', 'fill'):
    print(u'--- %s 样本 ---' % t)
    for r, v in by_type[t][:8]:
        print(u'  #%s → %r   解析尾: %s' % (r['id'], v, (r['analysis'] or u'')[-55:].replace(u'\n', u' ')))
