# -*- coding: utf-8 -*-
u"""裁剪试点：挑短题干题，生成区域小图 + 命中统计"""
import sqlite3, sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
import review_kit as rk

c = sqlite3.connect(r'data\app.db'); c.row_factory = sqlite3.Row
IMG = re.compile(u'【(?:IMG|FIG)[^】]*】')

# 挑 6 道短题干题（题干去图后 <14 字），且 src_seq 存在
rows = [r for r in c.execute("""SELECT q.id,q.resource_id,q.seq,q.src_seq,q.stem,q.qtype,
         r.subject,r.name,r.ext FROM questions q JOIN resources r ON r.id=q.resource_id
         WHERE q.pickable=1 AND q.src_seq>0 AND length(q.stem)>0""")
        if len(re.sub(u'\\s', u'', IMG.sub(u'', r['stem'] or u''))) < 14]
print('短题干可锚定题 %d' % len(rows))
ok = 0; tried = 0
head = []
for r in rows:
    q = dict(r)
    b = rk.locate_box(q)
    tried += 1
    if b:
        ok += 1
        if len(head) < 6:
            head.append((r, b))
    if tried >= 300:
        break
print('抽样 %d 题，定位成功 %d（%.0f%%）' % (tried, ok, 100.0 * ok / max(1, tried)))
print()
outs = []
for r, b in head:
    fn = rk.render_crop(r['resource_id'], dict(r))
    print('--- q=%s rid=%s %s 第%d页 rect=%s how=%s -> %s' %
          (r['id'], r['resource_id'], r['qtype'], b['page'],
           tuple(round(x) for x in b['rect']), b['how'], fn))
    print('    题干 %r' % re.sub(u'\n', u'|', r['stem'] or '')[:70])
    if fn:
        outs.append(os.path.join(rk.CACHE, fn))
print()
print('生成的裁剪图:', len(outs))
for p in outs:
    print('  %s %d bytes' % (p, os.path.getsize(p) if os.path.exists(p) else -1))
