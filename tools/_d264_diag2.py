# -*- coding: utf-8 -*-
"""D264 诊断2：标准试卷题号重复的根因（打印 _num + 题干前 24 字）"""
import sys, os, sqlite3
sys.path.insert(0, r'E:\jin\netclass')
sys.stdout.reconfigure(encoding='utf-8')
import parser as P

ROOT = r'E:\jin\netclass'
DB = os.path.join(ROOT, 'data', 'app.db')
TMP = os.path.join(ROOT, 'data', 'media', '_d264tmp')
P.MEDIA_DIR = TMP
con = sqlite3.connect(DB, timeout=120)
con.row_factory = sqlite3.Row

for rid in (737554, 732928, 732534):
    r = con.execute('SELECT id,name,path,subject FROM resources WHERE id=?', (rid,)).fetchone()
    res = P.parse_resource(dict(r))
    qs = res[1]
    print('\n=== %s %s  题%d ===' % (rid, (r['name'] or '')[:40], len(qs)))
    for q in qs:
        n = q.get('_num')
        print('seq%-3d num%-5s cov%.2f  %s' % (q['seq'], n, q.get('_cov', 0), (q.get('stem') or '')[:34].replace('\n', ' ')))
