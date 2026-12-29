# -*- coding: utf-8 -*-
u"""对比：库内 stem vs 启用 xaware 后重解析的 stem"""
import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass'); os.chdir(r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P
c = sqlite3.connect(r'data\app.db', timeout=120); c.row_factory = sqlite3.Row
for rid in (743366, 737034, 741444):
    res = c.execute('SELECT * FROM resources WHERE id=?', (rid,)).fetchone()
    print(u'\n==================== 卷 %d  %s' % (rid, res['name'][:44]))
    old = c.execute('SELECT seq,stem FROM questions WHERE resource_id=? AND pickable=1 ORDER BY seq LIMIT 3', (rid,)).fetchall()
    try:
        qs = P.parse_resource(dict(res))[1] or []
    except Exception as e:
        print(u'  解析失败', e)
        continue
    print(u'  旧库 %d 题 / 新解析 %d 题' % (c.execute('SELECT count(*) FROM questions WHERE resource_id=? AND pickable=1', (rid,)).fetchone()[0], len(qs)))
    nm = {q['seq']: q for q in qs}
    for o in old:
        n = nm.get(o['seq'])
        print(u'  --- seq %s' % o['seq'])
        print(u'   旧| %s' % o['stem'].replace('\n', u' ⏎ ')[:104])
        if n:
            print(u'   新| %s' % (n.get('stem') or u'').replace('\n', u' ⏎ ')[:104])
