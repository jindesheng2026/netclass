# -*- coding: utf-8 -*-
u"""P0 试重解：卷名下带「答案」的卷，重解能不能多抽到答案（不写库）"""
import os, sys, sqlite3, time
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
import parser, db

c = sqlite3.connect(r'data/app.db', timeout=60)
c.row_factory = sqlite3.Row
RIDS = [int(x) for x in sys.argv[1:]] or [20133, 31524, 27356]
for rid in RIDS:
    r = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    cur_n = c.execute('SELECT count(*) FROM questions WHERE resource_id=?', (rid,)).fetchone()[0]
    cur_a = c.execute('SELECT count(*) FROM questions WHERE resource_id=? AND has_answer=1', (rid,)).fetchone()[0]
    t0 = time.time()
    try:
        st, qs, msg, qual = parser.parse_resource(dict(r))
    except Exception as e:
        print(u'rid=%s 解析异常 %s' % (rid, e)); continue
    new_n = len(qs)
    new_a = sum(1 for q in qs if (q.get('answer') or u'').strip())
    print(u'\nrid=%s %s' % (rid, (r['name'] or '')[:46]))
    print(u'  库内: %d 题 / %d 有答案' % (cur_n, cur_a))
    print(u'  重解: %d 题 / %d 有答案   status=%s  %.1fs' % (new_n, new_a, st, time.time() - t0))
    if new_a > cur_a:
        print(u'  增量 +%d' % (new_a - cur_a))
    for q in qs[:3]:
        print(u'    seq%s [%s] ans=%r stem=%s' % (q.get('seq'), q.get('qtype'), (q.get('answer') or u'')[:20],
                                                (q.get('stem') or u'')[:50].replace('\n', ' ')))
