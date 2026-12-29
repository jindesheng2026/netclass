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
rows = c.execute("SELECT id,pickable,stem,answer,analysis FROM questions").fetchall()
inpool = 0
outpool = 0
for r in rows:
    if IS.py_r02_hold(r['stem'], r['answer'], r['analysis']):
        if r['pickable'] == 1:
            inpool += 1
        else:
            outpool += 1
print(u'R02：在池 %d 条，已出池 %d 条' % (inpool, outpool))
