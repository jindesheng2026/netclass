# -*- coding: utf-8 -*-
"""第四层探针：对短题干题跑 locate，看页码能不能定位、耗时多少"""
import sys, time, sqlite3, re
sys.path.insert(0, r'E:\jin\netclass')
import review_kit

IMG = re.compile(r'【(?:IMG|img|图)[^】]*】')
DB = r'E:\jin\netclass\data\app.db'
conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
rows = conn.execute("""
 SELECT q.id,q.resource_id,q.seq,q.src_seq,q.stem,q.images,q.options
 FROM questions q JOIN resources r ON r.id=q.resource_id
 WHERE q.pickable=1 AND r.subject='数学' AND r.grade IN ('七年级','八年级','九年级')
   AND length(trim(q.stem))<12
 ORDER BY q.id DESC LIMIT 8""").fetchall()
print('样本 %d 条' % len(rows))
for r in rows:
    q = dict(r)
    t = time.time()
    loc = review_kit.locate(q)
    dt = time.time() - t
    plain = IMG.sub('', q['stem'] or '')
    print('---')
    print('q=%s rid=%s seq=%s src_seq=%s' % (q['id'], q['resource_id'], q['seq'], q['src_seq']))
    print('  stem=%r  去图=%r 图=%s' % (q['stem'][:40], plain[:40], (q['images'] or '')[:60]))
    print('  -> pages=%s exact=%s total=%s pdf=%s  %.2fs' % (
        loc.get('pages'), loc.get('exact'), loc.get('total'),
        bool(loc.get('pdf')), dt))
