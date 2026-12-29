# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
d=json.load(open(os.path.join(ROOT,'scratch','D39','D39_abs_layer.json'),encoding='utf-8'))
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
for x in d['hi']:
    qid=int(x[0]); q=con.execute("""SELECT q.*,res.path FROM questions q JOIN resources res ON res.id=q.resource_id WHERE q.id=?""",(qid,)).fetchone()
    path=q['path'] or ''
    ok=os.path.exists(path)
    print('#%s rid%s %s | 源存在:%s'%(qid,q['resource_id'],'E盘' if ok else ('D盘缺' if path.startswith('D:') else '缺'),ok))
    print('   stem:',(q['stem'] or '')[:60].replace('\n',' '))
con.close()
