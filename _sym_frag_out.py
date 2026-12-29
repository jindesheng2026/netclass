# -*- coding: utf-8 -*-
"""纯符号残片 97 条一次性出池（真残 40 + 可救 29 + 未裁出 28）。

来源：data/export/纯符号残片目视核对_20261212.csv（目视结论已定，29 条「可救」也不重解析）。
只改 questions.pickable=0；整行备份 _sym_frag_out_bak，可一条 UPDATE 回购。

用法：python _sym_frag_out.py [--apply]
"""
import os, sys, csv, sqlite3, argparse

ROOT = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(ROOT, 'data', 'app.db')
SRC = os.path.join(ROOT, 'data', 'export', u'纯符号残片目视核对_20261212.csv')
OUT = os.path.join(ROOT, 'data', 'export', u'纯符号残片出池台账_20261212.csv')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    a = ap.parse_args()
    rows = []
    with open(SRC, encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            q = (r.get('qid') or '').strip()
            if q.isdigit():
                rows.append(r)
    qids = []
    for r in rows:
        i = int(r['qid'])
        if i not in qids:
            qids.append(i)
    print(u'清单 %d 条，去重 qid %d 个' % (len(rows), len(qids)))
    c = sqlite3.connect(DB, timeout=180)
    c.row_factory = sqlite3.Row
    inpool = [i for i in qids if c.execute('SELECT pickable FROM questions WHERE id=?', (i,)).fetchone() is not None
              and c.execute('SELECT pickable FROM questions WHERE id=?', (i,)).fetchone()[0] == 1]
    gone = [i for i in qids if i not in inpool]
    print(u'当前在池 %d 条；已不在池（前几轮已出）%d 条' % (len(inpool), len(gone)))
    before = c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0]
    print(u'在池 before %d → after %d' % (before, before - len(inpool)))
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u'题ID', u'卷ID', u'原卷题号', u'题干', u'目视结论', u'本次处置'])
        for r in rows:
            i = int(r['qid'])
            w.writerow([i, r.get('卷ID', ''), r.get('原卷题号', ''), (r.get('题干') or '')[:80].replace('\n', ' '),
                        r.get('目视结论', ''), u'出池' if i in inpool else u'已不在池'])
    print(u'台账 -> %s' % OUT)
    if not a.apply:
        print(u'(dry run)')
        return
    c.execute('DROP TABLE IF EXISTS _sym_frag_out_bak')
    c.execute('CREATE TABLE _sym_frag_out_bak AS SELECT * FROM questions WHERE 0')
    if inpool:
        c.execute('INSERT INTO _sym_frag_out_bak SELECT * FROM questions WHERE id IN (%s)'
                  % ','.join(map(str, inpool)))
    nb = c.execute('SELECT COUNT(*) FROM _sym_frag_out_bak').fetchone()[0]
    c.commit()
    print(u'备份 _sym_frag_out_bak: %d 行' % nb)
    if inpool:
        cur = c.execute('UPDATE questions SET pickable=0 WHERE pickable=1 AND id IN (%s)'
                        % ','.join(map(str, inpool)))
        c.commit()
        print(u'已出池 %d 条' % (cur.rowcount or 0))
    print(u'在池 after %d' % c.execute('SELECT COUNT(*) FROM questions WHERE pickable=1').fetchone()[0])


if __name__ == '__main__':
    main()
