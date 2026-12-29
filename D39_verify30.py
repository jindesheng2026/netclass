# -*- coding: utf-8 -*-
import os, sys, sqlite3, json
ROOT=r'E:\jin\netclass'; sys.path.insert(0,ROOT); os.chdir(ROOT)
import config
QIDS=[1960658,1960524,1961193,1946858,1881683,1879452,1914481,1858333,1881902,1860381,
 1857021,1947090,1951844,1950379,1946895,1950388,1952840,1964791,1947138,1947139,
 2228508,1946993,1901125,1901128,1851311,1851312,1851313,1851314,1851316,1851319]
con=sqlite3.connect('file:%s?mode=ro'%config.DB_PATH, uri=True); con.row_factory=sqlite3.Row
bad=0
for qid in QIDS:
    q=con.execute('SELECT id,qtype,answer,has_answer,analysis,images FROM questions WHERE id=?',(qid,)).fetchone()
    ok=q and q['answer'] and (q['analysis'] or '').strip() and len(q['analysis'])>30
    if not ok: bad+=1; print('!! 未闭环',qid,'ans',repr(q['answer']) if q else None)
    else:
        im=json.loads(q['images']) if q['images'] else []
        print('OK',qid,q['qtype'],repr(q['answer']),'ana',len(q['analysis']),'img',len(im))
print('\n未闭环:',bad)
for r in con.execute("SELECT (SELECT COUNT(*) FROM questions) t, (SELECT COUNT(*) FROM questions WHERE deleted=0) p, (SELECT COUNT(*) FROM questions WHERE has_answer=1) ha"):
    print('基线',dict(r))
con.close()
