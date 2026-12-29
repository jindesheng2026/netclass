# -*- coding: utf-8 -*-
"""答案单独文件卷标注（最终口径）：答案类命名且未标 → is_answer_key=1

口径：卷名属于 参考答案/答案版/评分标准/评分细则/（答案）/（答案及解析）/以「答案」结尾；
排除 含答案/附答案/带答案/及答案/有答案/含解析/附解析/有解析/解析式/学生版/无答案/教师版/空白版。
不隐藏任何题（前端只是打「答案卷 · 仅作答案对照」标签，不影响抽题池）。
备份表 _anskey_label_bak，回滚一条 UPDATE。
"""
import os, sys, re, csv, json, sqlite3, datetime, collections

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, 'data', 'app.db')
ANS = re.compile(u'（\\s*答案\\s*）|\\(\\s*答案\\s*\\)|答案版|参考答案|评分标准|评分细则|（答案及解析）|答案$')
BAD = re.compile(u'含答案|附答案|带答案|及答案|有答案|含解析|附解析|有解析|解析式|学生版|无答案|不含答案|教师版|空白版')


def main():
    apply_ = '--apply' in sys.argv
    c = sqlite3.connect(DB, timeout=180)
    c.row_factory = sqlite3.Row
    pool = collections.Counter()
    for r in c.execute("SELECT resource_id AS rid,COUNT(*) AS n FROM questions WHERE pickable=1 GROUP BY 1"):
        pool[r['rid']] = r['n']
    rows = []
    for r in c.execute("SELECT id,name,path,subject,question_count,answer_count,is_answer_key FROM resources"):
        nm = r['name'] or u''
        if r['is_answer_key'] or not nm or BAD.search(nm) or not ANS.search(nm):
            continue
        rows.append((r['id'], nm, r['subject'] or u'', pool.get(r['id'], 0),
                     r['question_count'], r['answer_count']))
    print(u'待标 %d 卷（其中在池题=0 的 %d）' % (
        len(rows), sum(1 for x in rows if x[3] == 0)))
    out = os.path.join(BASE, 'data', 'export', u'答案单独文件卷标is_answer_key清单_20261212.csv')
    with open(out, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow([u'卷ID', u'卷名', u'学科', u'在池题', u'解析出题数', u'有答案题数'])
        for x in rows:
            w.writerow(x)
    print(u'清单 -> %s' % out)
    if not apply_:
        print(u'（dry run，未写库）')
        return
    now = datetime.datetime.now().isoformat(timespec='seconds')
    c.execute('CREATE TABLE IF NOT EXISTS _anskey_label_bak(rid INT PRIMARY KEY, old INT, name TEXT, at TEXT)')
    for rid, nm, subj, n, qc, ac in rows:
        old = c.execute('SELECT is_answer_key FROM resources WHERE id=?', (rid,)).fetchone()[0]
        c.execute('INSERT OR REPLACE INTO _anskey_label_bak(rid,old,name,at) VALUES(?,?,?,?)', (rid, old, nm, now))
        c.execute('UPDATE resources SET is_answer_key=1 WHERE id=?', (rid,))
    c.commit()
    print(u'已标 %d 卷' % len(rows))
    print(u'现 is_answer_key=1 共 %d 卷；备份 _anskey_label_bak %d 行' % (
        c.execute('SELECT COUNT(*) FROM resources WHERE is_answer_key=1').fetchone()[0],
        c.execute('SELECT COUNT(*) FROM _anskey_label_bak').fetchone()[0]))


if __name__ == '__main__':
    main()
