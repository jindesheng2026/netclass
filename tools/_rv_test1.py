# -*- coding: utf-8 -*-
"""检查界面冒烟：每个病害码拉一次 /qc/review，看渲染出几题、页图几张、候选有没有。"""
import os, sys, traceback
os.chdir(r'E:\jin\netclass')
sys.path.insert(0, r'E:\jin\netclass')
import db

print('--- issue_registry ---')
for r in db.qall('SELECT code,name,last_count,length(judge_sql) L FROM issue_registry ORDER BY code'):
    print(r['code'], r['name'], r['last_count'], 'sql', r['L'])

print('--- R01 judge_sql ---')
r = db.q1("SELECT judge_sql FROM issue_registry WHERE code='R01'")
print((r or {}).get('judge_sql', '')[:300])

import app as A
A.app.config['TESTING'] = True
c = A.app.test_client()
with c.session_transaction() as s:
    s['uid'] = 2

for code in ('R01', 'R02', 'R04', 'R06', 'R07'):
    try:
        rv = c.get('/qc/review?code=' + code)
        body = rv.get_data(as_text=True)
        n = body.count('同意入库')
        print(code, rv.status_code, 'len', len(body), 'cards', n,
              '页面图', body.count('/qc/review/page/'),
              'ERR' if ('Traceback' in body or 'Internal Server Error' in body) else '')
        if rv.status_code != 200:
            print(body[:800])
    except Exception:
        print(code, 'EXC'); traceback.print_exc()
