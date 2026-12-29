# -*- coding: utf-8 -*-
u"""单条收尾：#1143138 answer 里混了【标注】"""
import os, sys, sqlite3, datetime
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
c.row_factory = sqlite3.Row
BAK = '_r02b_bak_20261211'
c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
qid = 1143138
r = c.execute('SELECT * FROM questions WHERE id=?', (qid,)).fetchone()
c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (qid,))
ana = (r['analysis'] or '') + '\n【标注】'
c.execute('UPDATE questions SET answer=?, analysis=? WHERE id=?', (u'①③④⑤', ana, qid))
c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
          (qid, r['resource_id'], 'R02', 'keep', u'答案尾部【标注】搬到解析', 2,
           datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
c.commit()
print(u'#%s answer=%s' % (qid, c.execute('SELECT answer FROM questions WHERE id=?', (qid,)).fetchone()[0]))
