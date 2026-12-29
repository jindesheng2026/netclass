# -*- coding: utf-8 -*-
"""按复核清单回滚误标的 is_answer_key（误标 + 待定两类）。"""
import os, sys, csv, sqlite3, datetime

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, 'data', 'app.db')
CSV = os.path.join(BASE, 'data', 'export', u'答案卷标注复核_20261212.csv')


def main():
    apply_ = '--apply' in sys.argv
    rows = list(csv.DictReader(open(CSV, encoding='utf-8-sig')))
    bad = [r for r in rows if r[u'复核结论'].startswith(u'误标') or r[u'复核结论'].startswith(u'待定')]
    print(u'待回滚 %d 卷（误标 %d，待定 %d）' % (
        len(bad), sum(1 for r in bad if r[u'复核结论'].startswith(u'误标')),
        sum(1 for r in bad if r[u'复核结论'].startswith(u'待定'))))
    if not apply_:
        for r in bad[:6]:
            print(u'  %s %s | %s' % (r[u'卷ID'], r[u'卷名'][:40], r[u'复核结论']))
        print(u'（dry run）')
        return
    c = sqlite3.connect(DB, timeout=120)
    now = datetime.datetime.now().isoformat(timespec='seconds')
    c.execute('CREATE TABLE IF NOT EXISTS _anskey_rollback_bak(rid INT PRIMARY KEY, name TEXT, verdict TEXT, at TEXT)')
    n = 0
    for r in bad:
        rid = int(r[u'卷ID'])
        c.execute('INSERT OR REPLACE INTO _anskey_rollback_bak(rid,name,verdict,at) VALUES(?,?,?,?)',
                  (rid, r[u'卷名'], r[u'复核结论'], now))
        c.execute('UPDATE resources SET is_answer_key=0 WHERE id=?', (rid,))
        n += 1
    c.commit()
    print(u'已回滚 %d 卷；现 is_answer_key=1 共 %d 卷' % (
        n, c.execute('SELECT COUNT(*) FROM resources WHERE is_answer_key=1').fetchone()[0]))


if __name__ == '__main__':
    main()
