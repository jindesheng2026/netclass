# -*- coding: utf-8 -*-
u"""把 9346 里「认领到同一题」的 3 条重复条出池（题干是选项堆，字面与干净条不同，
   dedup_dup 的逐字比对抓不到，只能靠整卷认领结果判）。"""
import os, sys, sqlite3, datetime
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
DB = os.path.join(ROOT, 'data', 'app.db')
BAK = '_r12_bak_20261211'
GO = '--go' in sys.argv
c = sqlite3.connect(DB, timeout=60)
c.row_factory = sqlite3.Row
c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
n = 0
for qid in (2086690, 2086694, 2086702):
    q = c.execute('SELECT id,resource_id,seq,pickable,substr(stem,1,34) s FROM questions WHERE id=?', (qid,)).fetchone()
    print(u'#%s seq=%s pickable=%s | %s' % (q['id'], q['seq'], q['pickable'], (q['s'] or '').replace('\n', ' ')))
    if not GO:
        continue
    c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (qid,))
    n += c.execute('UPDATE questions SET pickable=0 WHERE id=? AND pickable=1', (qid,)).rowcount
    c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
              (qid, q['resource_id'], 'R12', 'dedup', u'整卷认领发现是卷内重复题，移出抽题池', 2,
               datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
if GO:
    c.commit()
    print(u'已出池 %d 条' % n)
else:
    print(u'预演，未写库')
