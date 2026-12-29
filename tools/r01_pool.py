# -*- coding: utf-8 -*-
u"""R01 存量出池：题干被版面抽取压成「1 1 1」数字行的题（严判据，宁缺勿错）
用法：--limit N 只看前 N 条；--go 写库
"""
import os, sys, re, sqlite3, datetime
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT)
c = sqlite3.connect(os.path.join(ROOT, 'data', 'app.db'), timeout=60)
c.row_factory = sqlite3.Row
import issue_gate as G

limit = None
if '--limit' in sys.argv:
    limit = int(sys.argv[sys.argv.index('--limit') + 1])
DRY = '--go' not in sys.argv

rows = c.execute("SELECT id,resource_id,seq,pickable,stem FROM questions WHERE stem LIKE '%1 1 1%'").fetchall()
hit = [r for r in rows if G.r01_frag(r['stem'] or u'', u'', u'')]
print(u'严判据命中 %d 条，其中在池 %d' % (len(hit), sum(1 for r in hit if r['pickable'])))
for r in hit[:6]:
    print(u'  #%s rid=%s pick=%s  %s' % (r['id'], r['resource_id'], r['pickable'],
                                        (r['stem'] or u'').replace(u'\n', u' ⏎ ')[:90]))
if limit:
    hit = hit[:limit]

if DRY:
    print(u'\n[dry-run] 未写库')
    sys.exit(0)

BAK = '_r01_bak_20261211'
c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
c.execute("""CREATE TABLE IF NOT EXISTS quality_flags(
    qid INTEGER, rid INTEGER, flag TEXT, sev INTEGER, detail TEXT,
    detected_at TEXT, source TEXT, active INTEGER DEFAULT 1, PRIMARY KEY(qid, flag))""")
n_pool = 0
for r in hit:
    c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (r['id'],))
    if r['pickable']:
        c.execute('UPDATE questions SET pickable=0 WHERE id=?', (r['id'],))
        n_pool += 1
    c.execute("""INSERT INTO quality_flags(qid,rid,flag,sev,detail,detected_at,source)
        VALUES(?,?,?,?,?,?,?) ON CONFLICT(qid,flag) DO UPDATE SET sev=excluded.sev,
        detail=excluded.detail, detected_at=excluded.detected_at, source=excluded.source, active=1""",
              (r['id'], r['resource_id'], 'issue_r01_frag', 1,
               u'R01 公式角标被压成数字行，纯文本无法确定还原，留待版面几何重建', now, 'r01_pool'))
    c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
              (r['id'], r['resource_id'], 'R01', 'out', u'碎片出池，待版面重建', 2, now))
c.commit()
print(u'\n已处理 %d 条，出池 %d 条，备份 %s' % (len(hit), n_pool, BAK))
print(u'现在在池总数 %d' % c.execute('SELECT count(*) FROM questions WHERE pickable=1').fetchone()[0])
