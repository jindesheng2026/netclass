# -*- coding: utf-8 -*-
import os, re, sqlite3
DB = r'E:\jin\netclass\data\app.db'
MEDIA = r'E:\jin\netclass\data\media'
IMG = re.compile(r'【IMG:([^】]+)】')

con = sqlite3.connect(DB)
con.row_factory = sqlite3.Row
q = con.execute('SELECT * FROM questions WHERE id=1845514').fetchone()
if not q:
    print('没有这题')
    raise SystemExit
print('卷', q['resource_id'], '序号', q['seq'], '题型', q['qtype'], 'pickable', q['pickable'])
r = con.execute('SELECT id, name, path FROM resources WHERE id=?', (q['resource_id'],)).fetchone()
print('卷名', r['name'])
print('路径', r['path'])
for f in ('stem', 'options', 'answer', 'analysis'):
    t = q[f] or ''
    marks = IMG.findall(t)
    print('\n[%s] 长度 %d  图标记 %d 个 %s' % (f, len(t), len(marks), marks))
    print(t[:400].replace('\n', ' ⏎ '))
    for fn in marks:
        p = os.path.join(MEDIA, str(q['resource_id']), fn)
        print('    %s  存在=%s  %s' % (fn, os.path.exists(p),
                                       ('%d KB' % (os.path.getsize(p) // 1024)) if os.path.exists(p) else ''))
d = os.path.join(MEDIA, str(q['resource_id']))
print('\nmedia 目录存在=%s' % os.path.isdir(d))
if os.path.isdir(d):
    fs = os.listdir(d)
    print('目录内文件数', len(fs), fs[:12])
