# -*- coding: utf-8 -*-
u"""卷内重复题去重：同卷内题干+选项完全相同的题，只留在池里 seq 最小的一条，
   其余置 pickable=0 并备份、记日志。默认预演，--go 才写库。

   用法：python tools\\dedup_dup.py [--limit N] [--go]
"""
import os, sys, sqlite3, datetime

ROOT = r'E:\jin\netclass'
sys.path.insert(0, ROOT); os.chdir(ROOT)
sys.stdout.reconfigure(encoding='utf-8')
DB = os.path.join(ROOT, 'data', 'app.db')
TODAY = datetime.date.today().strftime('%Y%m%d')
CODE = 'R12'
BAK = '_r12_bak_' + TODAY


def main():
    go = '--go' in sys.argv
    limit = None
    for a in sys.argv:
        if a.startswith('--limit'):
            limit = int(a.split('=')[1]) if '=' in a else None
    if '--limit' in sys.argv:
        i = sys.argv.index('--limit')
        if i + 1 < len(sys.argv):
            limit = int(sys.argv[i + 1])
    c = sqlite3.connect(DB, timeout=120)
    c.row_factory = sqlite3.Row
    rows = c.execute("""
        SELECT resource_id rid,
               replace(replace(coalesce(stem,''),' ',''),char(10),'') k1,
               replace(replace(coalesce(options,''),' ',''),char(10),'') k2,
               group_concat(id) ids, count(*) n
        FROM questions
        WHERE pickable=1 AND length(coalesce(stem,''))>=12
        GROUP BY resource_id, k1, k2 HAVING n>1
        ORDER BY resource_id""").fetchall()
    kill = []
    for r in rows:
        ids = [int(x) for x in r['ids'].split(',')]
        qseq = {}
        for i in ids:
            qseq[i] = c.execute('SELECT seq FROM questions WHERE id=?', (i,)).fetchone()[0] or 0
        ids.sort(key=lambda i: (qseq[i], i))
        kill.extend(ids[1:])
    if limit:
        kill = kill[:limit]
    print(u'待去重 %d 条（涉及 %d 卷）' % (len(kill), len(rows)))
    for i in kill[:10]:
        q = c.execute('SELECT id,resource_id,seq,substr(stem,1,36) s FROM questions WHERE id=?', (i,)).fetchone()
        print(u'  #%s 卷%s seq=%s | %s' % (q['id'], q['resource_id'], q['seq'], (q['s'] or '').replace('\n', ' ')))
    if not go:
        print(u'预演，未写库。加 --go 执行。')
        return
    c.execute('CREATE TABLE IF NOT EXISTS %s AS SELECT * FROM questions WHERE 0' % BAK)
    cur = 0
    for i in kill:
        c.execute('INSERT OR IGNORE INTO %s SELECT * FROM questions WHERE id=?' % BAK, (i,))
        cur += c.execute('UPDATE questions SET pickable=0 WHERE id=? AND pickable=1', (i,)).rowcount
        q = c.execute('SELECT resource_id FROM questions WHERE id=?', (i,)).fetchone()
        c.execute("INSERT INTO q_review_log(qid,rid,code,action,detail,uid,at) VALUES(?,?,?,?,?,?,?)",
                  (i, q[0], CODE, 'dedup', u'同卷重复题，移出抽题池', 2,
                   datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
    c.commit()
    print(u'已置 pickable=0 共 %d 条，备份表 %s' % (cur, BAK))


if __name__ == '__main__':
    main()
