# -*- coding: utf-8 -*-
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import issue_scan as IS
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=120)
c.row_factory = sqlite3.Row
for r in c.execute("SELECT id,resource_id,pickable,stem,answer,analysis FROM questions").fetchall():
    if r['pickable'] == 1 and IS.py_r02_hold(r['stem'], r['answer'], r['analysis']):
        print(u'#%s rid=%s' % (r['id'], r['resource_id']))
        print(u'  stem: %s' % (r['stem'] or '').replace('\n', ' | ')[:120])
        print(u'  ans : %s' % (r['answer'] or '').replace('\n', ' | ')[:300])
        print(u'  ana : %s' % (r['analysis'] or '').replace('\n', ' | ')[:160])
