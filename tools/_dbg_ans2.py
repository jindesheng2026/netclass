# -*- coding: utf-8 -*-
import os, sqlite3, sys
sys.path.insert(0, r'E:\jin\netclass')
os.chdir(r'E:\jin\netclass')
import importlib.util
spec = importlib.util.spec_from_file_location('a2', r'E:\jin\netclass\tools\cm3_ans2.py')
a2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(a2)

DB = r'E:\jin\netclass\data\app.db'
con = sqlite3.connect('file:%s?mode=ro' % DB, uri=True)
con.row_factory = sqlite3.Row
rid = int(sys.argv[1])
mode, fills, info = a2.plan_for_rid(con, rid)
print('info', info, 'mode', mode, 'fills', len(fills))
qs = con.execute('SELECT seq,qtype,substr(COALESCE(answer,""),1,40) a,has_answer FROM questions '
                 'WHERE resource_id=? AND pickable=1 ORDER BY seq,id', (rid,)).fetchall()
print('已有答案的前 8 条:')
for q in qs:
    if q['has_answer']:
        print('  seq', q['seq'], q['qtype'], '|', q['a'].replace('\n', ' '))
print('总题数', len(qs), '有答案', sum(1 for q in qs if q['has_answer']))