# -*- coding: utf-8 -*-
u"""单卷 dry 抽取：打印前几题的 stem/options/images"""
import os, sys, sqlite3, json
ROOT = r'E:\jin\netclass'
os.chdir(ROOT); sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding='utf-8')
os.environ['PARSE_XAWARE'] = '1'
import parser as P
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=180)
c.row_factory = sqlite3.Row
rid = int(sys.argv[1]) if len(sys.argv) > 1 else 742769
res = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
qs = P.parse_resource(dict(res))[1] or []
print(u'卷%d 解析出 %d 题' % (rid, len(qs)))
for q in qs[:3]:
    print(u'\nseq=%s qtype=%s' % (q.get('seq'), q.get('qtype')))
    print(u' stem=%r' % (q.get('stem') or u'')[:200])
    print(u' options=%r' % (q.get('options') or u'')[:300])
    print(u' images=%r' % (q.get('images') or [])[:6])
