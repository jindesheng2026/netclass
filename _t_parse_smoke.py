# -*- coding: utf-8 -*-
import os, sys, sqlite3
BASE = r"E:\jin\netclass"
sys.path.insert(0, BASE)
import textkit, parser, tempfile
rid = 737572
c = sqlite3.connect(os.path.join(BASE, 'data', 'app.db'))
row = c.execute('select path,subject from resources where id=?', (rid,)).fetchone()
md = tempfile.mkdtemp()
lines, nimg = textkit.extract_text_lines(row[0], md, 'p%d' % rid, subsup=False, rich=False, xaware=False)
print('文本行', len(lines), '图', nimg)
qs = parser.parse_lines(lines, unit_hint='', subject=row[1] or '数学')
print('解析题数', len(qs), '库内', c.execute('select count(*) from questions where resource_id=?', (rid,)).fetchone()[0])
for q in qs[:3]:
    print('  seq%s' % q.get('seq'), (q.get('stem') or u'')[:70].replace(u'\n', ' '))
import img_guard
print('守卫', img_guard.sanitize(qs))
