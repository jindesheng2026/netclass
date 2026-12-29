# -*- coding: utf-8 -*-
u"""R02 剩余抽样：看 answer 里标签与答案本体的相对位置"""
import os, sys, sqlite3
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import issue_scan as IS

c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=120)
c.row_factory = sqlite3.Row
rows = c.execute("SELECT id,resource_id,stem,answer,analysis,qtype FROM questions WHERE pickable=1").fetchall()
hit = []
for r in rows:
    if IS.py_r02_hold(r['stem'], r['answer'], r['analysis']):
        hit.append(r)
print(u'R02 命中 %d' % len(hit))
for r in hit[:8]:
    a = (r['answer'] or '').replace('\n', ' | ')
    print(u'--- #%s rid=%s %s' % (r['id'], r['resource_id'], r['qtype']))
    print(u'  ans: %s' % a[:260])
    print(u'  ana: %s' % (r['analysis'] or '').replace('\n', ' | ')[:120])
