# -*- coding: utf-8 -*-
"""答案卷（is_answer_key=1）的在池题出池：这些"题"的正文是解题过程，留在池里等于把答案当题发。

备份 _anskey_pool_bak（整行 JSON），回滚一条 UPDATE。
"""
import os, sys, json, sqlite3, datetime, collections

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, 'data', 'app.db')


def main():
    apply_ = '--apply' in sys.argv
    c = sqlite3.connect(DB, timeout=180)
    c.row_factory = sqlite3.Row
    rows = c.execute("""SELECT q.id, q.resource_id, r.subject FROM questions q
                        JOIN resources r ON r.id=q.resource_id
                        WHERE q.pickable=1 AND r.is_answer_key=1""").fetchall()
    print(u'答案卷在池题 %d 条，涉及 %d 卷' % (
        len(rows), len({r['resource_id'] for r in rows})))
    print(u'按学科:', dict(collections.Counter(r['subject'] or u'' for r in rows)))
    if not apply_:
        print(u'（dry run）')
        return
    now = datetime.datetime.now().isoformat(timespec='seconds')
    c.execute('CREATE TABLE IF NOT EXISTS _anskey_pool_bak(qid INT PRIMARY KEY, rid INT, payload TEXT, at TEXT)')
    for r in rows:
        full = c.execute('SELECT * FROM questions WHERE id=?', (r['id'],)).fetchone()
        c.execute('INSERT OR REPLACE INTO _anskey_pool_bak(qid,rid,payload,at) VALUES(?,?,?,?)',
                  (r['id'], r['resource_id'], json.dumps(dict(full), ensure_ascii=False), now))
        c.execute('UPDATE questions SET pickable=0 WHERE id=?', (r['id'],))
    c.commit()
    n = c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
    print(u'已出池 %d 条，在池现 %d 条；备份 _anskey_pool_bak %d 行' % (
        len(rows), n, c.execute('SELECT COUNT(*) FROM _anskey_pool_bak').fetchone()[0]))


if __name__ == '__main__':
    main()
