# -*- coding: utf-8 -*-
u"""R13 页脚冒充题：全库出池（3 条）。预演不加 --go。"""
import os, sys, sqlite3, datetime
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import issue_gate as G

DB = os.path.join(ROOT, 'data', 'app.db')
BAK = '_r13_bak_20261211'
GO = '--go' in sys.argv
c = sqlite3.connect(DB, timeout=90)
c.row_factory = sqlite3.Row
rows = c.execute("""SELECT id,resource_id,seq,stem,answer,analysis FROM questions
                    WHERE pickable=1 AND length(coalesce(stem,''))<=80""").fetchall()
kill = []
for r in rows:
    if G.r13_footer(r['stem'], r['answer'], r['analysis']):
        kill.append(r)
print(u'命中 %d 条' % len(kill))
for r in kill:
    print(u'  #%s 卷%s seq=%s | %s' % (r['id'], r['resource_id'], r['seq'], (r['stem'] or '').replace('\n', ' ')[:44]))
if not GO:
    print(u'预演，未写库')
    raise SystemExit
c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
n = 0
for r in kill:
    c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (r['id'],))
    n += c.execute('UPDATE questions SET pickable=0 WHERE id=? AND pickable=1', (r['id'],)).rowcount
    c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
              (r['id'], r['resource_id'], 'R13', 'dedup', u'页脚冒充题，移出抽题池', 2,
               datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
c.commit()
print(u'已出池 %d 条，备份 %s' % (n, BAK))
