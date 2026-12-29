# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for q in (2140742,1873639):
    r=con.execute('select options,answer,analysis,images,stem from questions where id=?',(q,)).fetchone()
    print('#%d 存在'%q)
    print('  options',r['options']); print('  answer',r['answer']); print('  images',r['images'])
    print('  析含题型十八?', '题型十八' in (r['analysis'] or ''))
for q in (2147637,1861420,2149494,2136389,2141497):
    r=con.execute('select id from questions where id=?',(q,)).fetchone()
    print('#%d 已移除:'%q, r is None)
# 基线
print('基线',con.execute('select count(*) t from questions').fetchone()['t'],
      con.execute('select count(*) p from questions where pickable=1').fetchone()['p'])
con.close()
